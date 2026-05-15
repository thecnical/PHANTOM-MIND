"""
PHANTOM MIND v5.0 - Autonomous Defense Engine
Zero-touch defensive operations with hard-coded whitelists and approval workflows
"""

import asyncio
import subprocess
import sys
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set
from loguru import logger
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import Config
from models.autonomous import (
    DefenseRule, DefenseAction, DefenseWhitelist, DefenseStats,
    DefenseActionType, DefenseStatus
)


class AutonomousDefenseEngine:
    """
    Zero-touch autonomous defense engine
    - Hard-coded whitelists for safe automation
    - Approval workflow for dangerous actions
    - Rollback capabilities
    - Audit trail
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.scheduler = AsyncIOScheduler()
        
        # Hard-coded whitelists for safe automation
        self.ip_whitelist: Set[str] = {
            '127.0.0.1', '::1',  # Localhost
            '192.168.0.0/16',  # Private networks
            '10.0.0.0/8',      # Private networks
            '172.16.0.0/12'    # Private networks
        }
        
        self.hostname_whitelist: Set[str] = {
            'localhost', 'phantom-mind.local'
        }
        
        self.user_whitelist: Set[str] = {
            'admin', 'root', 'phantom-admin'
        }
        
        # Defense rules
        self.rules: Dict[str, DefenseRule] = {}
        self._initialize_default_rules()
        
        # Actions history
        self.actions: Dict[str, DefenseAction] = {}
        
        # Whitelist entries
        self.whitelist: Dict[str, DefenseWhitelist] = {}
        
        # Cooldown tracking
        self.cooldowns: Dict[str, datetime] = {}
        
        # Safety mode - if False, only log actions without executing
        self.safety_mode: bool = getattr(config, 'DEFENSE_SAFETY_MODE', True)
        
        # Track real system changes for rollback
        self._system_changes: Dict[str, Dict[str, Any]] = {}
        
        self.system_metrics = {
            'total_actions': 0,
            'successful_actions': 0,
            'failed_actions': 0,
            'blocked_ips': 0,
            'isolated_hosts': 0,
            'auto_approved': 0,
            'manual_approved': 0,
            'rollbacks_performed': 0
        }
    
    def _initialize_default_rules(self):
        """Initialize default defense rules"""
        default_rules = [
            DefenseRule(
                rule_id="block-malicious-ip",
                name="Block Malicious IP",
                description="Block IP addresses associated with malicious activity",
                action_type=DefenseActionType.BLOCK_IP,
                condition={"severity": "CRITICAL", "event_type": "malicious_connection"},
                severity_threshold="CRITICAL",
                auto_approve=False,
                cooldown_seconds=3600,
                enabled=True
            ),
            DefenseRule(
                rule_id="isolate-compromised-host",
                name="Isolate Compromised Host",
                description="Network isolation for hosts showing compromise indicators",
                action_type=DefenseActionType.ISOLATE_HOST,
                condition={"severity": "CRITICAL", "event_type": "host_compromise"},
                severity_threshold="CRITICAL",
                auto_approve=False,
                cooldown_seconds=1800,
                enabled=True
            ),
            DefenseRule(
                rule_id="kill-malicious-process",
                name="Kill Malicious Process",
                description="Terminate processes matching known malicious patterns",
                action_type=DefenseActionType.KILL_PROCESS,
                condition={"severity": "HIGH", "event_type": "malicious_process"},
                severity_threshold="HIGH",
                auto_approve=False,
                cooldown_seconds=300,
                enabled=True
            ),
            DefenseRule(
                rule_id="alert-on-suspicious",
                name="Alert on Suspicious Activity",
                description="Send alert for suspicious activity (no action)",
                action_type=DefenseActionType.ALERT_ONLY,
                condition={"severity": "MEDIUM"},
                severity_threshold="MEDIUM",
                auto_approve=True,
                cooldown_seconds=60,
                enabled=True
            )
        ]
        
        for rule in default_rules:
            self.rules[rule.rule_id] = rule
        
        logger.info(f"Initialized {len(default_rules)} default defense rules")
    
    async def start(self):
        """Initialize autonomous defense engine"""
        logger.info("Starting Autonomous Defense Engine v5.0")
        
        # Start scheduler
        self.scheduler.start()
        
        # Schedule cleanup task
        self.scheduler.add_job(
            self._cleanup_old_actions,
            'interval',
            hours=1,
            id='cleanup_actions'
        )
        
        # Schedule cooldown cleanup
        self.scheduler.add_job(
            self._cleanup_cooldowns,
            'interval',
            minutes=5,
            id='cleanup_cooldowns'
        )
        
        self.running = True
        logger.info("Autonomous Defense Engine started")
    
    async def stop(self):
        """Stop autonomous defense engine"""
        logger.info("Stopping Autonomous Defense Engine")
        self.running = False
        self.scheduler.shutdown()
        logger.info("Autonomous Defense Engine stopped")
    
    def is_whitelisted(self, entry_type: str, value: str) -> bool:
        """Check if value is whitelisted"""
        if entry_type == "ip":
            return self._is_ip_whitelisted(value)
        elif entry_type == "hostname":
            return value in self.hostname_whitelist or value in self.whitelist
        elif entry_type == "user":
            return value in self.user_whitelist or value in self.whitelist
        return False
    
    def _is_ip_whitelisted(self, ip: str) -> bool:
        """Check if IP is in whitelist"""
        # Direct match
        if ip in self.ip_whitelist:
            return True
        
        # CIDR check (simplified)
        if any(ip.startswith(prefix.replace('/0', '').replace('/8', '').replace('/16', '')) 
               for prefix in self.ip_whitelist if '/' in prefix):
            return True
        
        # Check dynamic whitelist
        for entry in self.whitelist.values():
            if entry.type == "ip" and entry.value == ip:
                return True
        
        return False
    
    async def evaluate_action(self, rule_id: str, session_id: str, target: str, 
                            severity: str, event_data: Dict[str, Any]) -> Optional[DefenseAction]:
        """Evaluate if defense action should be triggered"""
        rule = self.rules.get(rule_id)
        if not rule or not rule.enabled:
            logger.warning(f"Rule {rule_id} not found or disabled")
            return None
        
        # Check severity threshold
        severity_order = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFO': 0}
        if severity_order.get(severity, 0) < severity_order.get(rule.severity_threshold, 0):
            logger.debug(f"Severity {severity} below threshold {rule.severity_threshold}")
            return None
        
        # Check cooldown
        cooldown_key = f"{rule_id}_{target}"
        if cooldown_key in self.cooldowns:
            if datetime.now() - self.cooldowns[cooldown_key] < timedelta(seconds=rule.cooldown_seconds):
                logger.debug(f"Rule {rule_id} on cooldown for {target}")
                return None
        
        # Check whitelist
        if self.is_whitelisted(rule.action_type.value.split('_')[1], target):
            logger.warning(f"Target {target} is whitelisted, skipping action")
            return None
        
        # Create action
        action = DefenseAction(
            action_id=str(uuid.uuid4()),
            rule_id=rule_id,
            session_id=session_id,
            action_type=rule.action_type,
            target=target,
            status=DefenseStatus.PENDING
        )
        
        self.actions[action.action_id] = action
        
        # Set cooldown
        self.cooldowns[cooldown_key] = datetime.now()
        
        logger.info(f"Created defense action {action.action_id} for rule {rule_id}")
        return action
    
    async def execute_action(self, action_id: str, auto_approve: bool = False) -> bool:
        """Execute defense action"""
        action = self.actions.get(action_id)
        if not action:
            logger.error(f"Action {action_id} not found")
            return False
        
        rule = self.rules.get(action.rule_id)
        if not rule:
            logger.error(f"Rule {action.rule_id} not found")
            return False
        
        # Check approval requirement
        if not rule.auto_approve and not auto_approve:
            action.status = DefenseStatus.PENDING
            logger.info(f"Action {action_id} requires manual approval")
            return False
        
        action.status = DefenseStatus.EXECUTING
        
        try:
            # Execute based on action type
            success = await self._execute_defense_action(action)
            
            if success:
                action.status = DefenseStatus.COMPLETED
                action.completed_at = datetime.now().isoformat()
                action.result = "Action executed successfully"
                
                self.system_metrics['total_actions'] += 1
                self.system_metrics['successful_actions'] += 1
                
                if auto_approve or rule.auto_approve:
                    self.system_metrics['auto_approved'] += 1
                else:
                    self.system_metrics['manual_approved'] += 1
                
                # Update specific metrics
                if action.action_type == DefenseActionType.BLOCK_IP:
                    self.system_metrics['blocked_ips'] += 1
                elif action.action_type == DefenseActionType.ISOLATE_HOST:
                    self.system_metrics['isolated_hosts'] += 1
                
                logger.info(f"Action {action_id} executed successfully")
                return True
            else:
                action.status = DefenseStatus.FAILED
                action.completed_at = datetime.now().isoformat()
                action.result = "Action execution failed"
                
                self.system_metrics['total_actions'] += 1
                self.system_metrics['failed_actions'] += 1
                
                logger.error(f"Action {action_id} execution failed")
                return False
                
        except Exception as e:
            action.status = DefenseStatus.FAILED
            action.completed_at = datetime.now().isoformat()
            action.result = f"Error: {str(e)}"
            
            self.system_metrics['total_actions'] += 1
            self.system_metrics['failed_actions'] += 1
            
            logger.error(f"Error executing action {action_id}: {e}")
            return False
    
    async def _execute_defense_action(self, action: DefenseAction) -> bool:
        """Execute the actual defense action using real system commands"""
        logger.info(f"Executing {action.action_type.value} on {action.target} (safety_mode={self.safety_mode})")
        
        if self.safety_mode:
            logger.warning(f"SAFETY MODE: Action {action.action_type.value} on {action.target} logged but NOT executed")
            action.result = f"[SAFETY MODE] {action.action_type.value} on {action.target} would have been executed"
            return True
        
        try:
            if action.action_type == DefenseActionType.BLOCK_IP:
                return await self._block_ip(action.target, action.action_id)
            elif action.action_type == DefenseActionType.ISOLATE_HOST:
                return await self._isolate_host(action.target, action.action_id)
            elif action.action_type == DefenseActionType.KILL_PROCESS:
                return await self._kill_process(action.target, action.action_id)
            elif action.action_type == DefenseActionType.ALERT_ONLY:
                logger.info(f"ALERT: Suspicious activity detected for {action.target}")
                return True
            else:
                logger.warning(f"Unknown action type: {action.action_type}")
                return False
        except Exception as e:
            logger.error(f"Error executing defense action: {e}")
            return False
    
    async def _block_ip(self, ip: str, action_id: str) -> bool:
        """Block IP address using iptables (Linux) or netsh (Windows)"""
        if sys.platform == "win32":
            # Windows: use netsh
            cmd = ["netsh", "advfirewall", "firewall", "add", "rule",
                   f"name=PHANTOM_BLOCK_{action_id}", "dir=in", "action=block",
                   f"remoteip={ip}"]
        else:
            # Linux: use iptables
            cmd = ["iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self._system_changes[action_id] = {
                    'type': 'block_ip',
                    'target': ip,
                    'cmd': cmd
                }
                logger.info(f"Blocked IP {ip}")
                return True
            else:
                logger.error(f"Failed to block IP {ip}: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Error blocking IP {ip}: {e}")
            return False
    
    async def _isolate_host(self, hostname: str, action_id: str) -> bool:
        """Isolate host by disabling network interfaces"""
        try:
            if sys.platform == "win32":
                # Windows: disable all non-loopback adapters
                cmd = ["powershell", "-Command",
                       "Get-NetAdapter | Where-Object {$_.Status -eq 'Up' -and $_.Name -notlike '*Loopback*'} | Disable-NetAdapter -Confirm:$false"]
            else:
                # Linux: bring down all non-loopback interfaces
                cmd = ["bash", "-c",
                       "for iface in $(ip -o link show | awk -F': ' '{print $2}' | grep -v lo); do ip link set $iface down; done"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if result.returncode == 0:
                self._system_changes[action_id] = {
                    'type': 'isolate_host',
                    'target': hostname,
                    'cmd': cmd
                }
                logger.info(f"Isolated host {hostname}")
                return True
            else:
                logger.error(f"Failed to isolate host {hostname}: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Error isolating host {hostname}: {e}")
            return False
    
    async def _kill_process(self, process_name: str, action_id: str) -> bool:
        """Kill process by name"""
        try:
            if sys.platform == "win32":
                cmd = ["taskkill", "/F", "/IM", process_name]
            else:
                cmd = ["pkill", "-f", process_name]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                self._system_changes[action_id] = {
                    'type': 'kill_process',
                    'target': process_name,
                    'cmd': cmd
                }
                logger.info(f"Killed process {process_name}")
                return True
            else:
                logger.error(f"Failed to kill process {process_name}: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Error killing process {process_name}: {e}")
            return False
    
    async def rollback_action(self, action_id: str) -> bool:
        """Rollback a defense action"""
        action = self.actions.get(action_id)
        if not action:
            logger.error(f"Action {action_id} not found")
            return False
        
        if action.status != DefenseStatus.COMPLETED:
            logger.warning(f"Cannot rollback action with status {action.status}")
            return False
        
        # Create rollback action
        rollback_id = str(uuid.uuid4())
        rollback_action = DefenseAction(
            action_id=rollback_id,
            rule_id=f"rollback_{action.rule_id}",
            session_id=action.session_id,
            action_type=action.action_type,
            target=action.target,
            status=DefenseStatus.PENDING
        )
        
        self.actions[rollback_id] = action.rollback_action_id = rollback_id
        
        # Execute rollback
        success = await self._execute_rollback(action)
        
        if success:
            action.status = DefenseStatus.ROLLED_BACK
            rollback_action.status = DefenseStatus.COMPLETED
            rollback_action.completed_at = datetime.now().isoformat()
            rollback_action.result = "Rollback executed successfully"
            
            self.system_metrics['rollbacks_performed'] += 1
            
            logger.info(f"Action {action_id} rolled back successfully")
            return True
        else:
            rollback_action.status = DefenseStatus.FAILED
            rollback_action.completed_at = datetime.now().isoformat()
            rollback_action.result = "Rollback failed"
            
            logger.error(f"Rollback of action {action_id} failed")
            return False
    
    async def _execute_rollback(self, action: DefenseAction) -> bool:
        """Execute rollback of defense action using real system commands"""
        logger.info(f"Rolling back {action.action_type.value} on {action.target}")
        
        if self.safety_mode:
            logger.warning(f"SAFETY MODE: Rollback of {action.action_type.value} on {action.target} logged but NOT executed")
            return True
        
        change = self._system_changes.get(action.action_id)
        if not change:
            logger.warning(f"No system change record for action {action.action_id}")
            return True
        
        try:
            if change['type'] == 'block_ip':
                return await self._rollback_block_ip(change['target'], action.action_id)
            elif change['type'] == 'isolate_host':
                return await self._rollback_isolate_host(change['target'], action.action_id)
            elif change['type'] == 'kill_process':
                # Cannot restart a killed process - log only
                logger.info(f"Cannot rollback process kill for {change['target']}")
                return True
            else:
                return True
        except Exception as e:
            logger.error(f"Error rolling back action: {e}")
            return False
    
    async def _rollback_block_ip(self, ip: str, action_id: str) -> bool:
        """Remove IP block"""
        try:
            if sys.platform == "win32":
                cmd = ["netsh", "advfirewall", "firewall", "delete", "rule",
                       f"name=PHANTOM_BLOCK_{action_id}"]
            else:
                cmd = ["iptables", "-D", "INPUT", "-s", ip, "-j", "DROP"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info(f"Unblocked IP {ip}")
                return True
            else:
                logger.error(f"Failed to unblock IP {ip}: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Error unblocking IP {ip}: {e}")
            return False
    
    async def _rollback_isolate_host(self, hostname: str, action_id: str) -> bool:
        """Re-enable network interfaces"""
        try:
            if sys.platform == "win32":
                cmd = ["powershell", "-Command",
                       "Get-NetAdapter | Where-Object {$_.Status -eq 'Disabled' -and $_.Name -notlike '*Loopback*'} | Enable-NetAdapter -Confirm:$false"]
            else:
                cmd = ["bash", "-c",
                       "for iface in $(ip -o link show | awk -F': ' '{print $2}' | grep -v lo); do ip link set $iface up; done"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            if result.returncode == 0:
                logger.info(f"Re-enabled network interfaces for {hostname}")
                return True
            else:
                logger.error(f"Failed to re-enable interfaces: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Error re-enabling interfaces: {e}")
            return False
    
    def add_whitelist_entry(self, entry_type: str, value: str, reason: str, 
                          expires_at: Optional[str] = None) -> DefenseWhitelist:
        """Add whitelist entry"""
        entry = DefenseWhitelist(
            entry_id=str(uuid.uuid4()),
            type=entry_type,
            value=value,
            reason=reason,
            added_at=datetime.now().isoformat(),
            expires_at=expires_at
        )
        
        self.whitelist[entry.entry_id] = entry
        logger.info(f"Added whitelist entry: {entry_type}={value}")
        return entry
    
    def remove_whitelist_entry(self, entry_id: str) -> bool:
        """Remove whitelist entry"""
        if entry_id in self.whitelist:
            del self.whitelist[entry_id]
            logger.info(f"Removed whitelist entry {entry_id}")
            return True
        return False
    
    def get_rules(self) -> List[DefenseRule]:
        """Get all defense rules"""
        return list(self.rules.values())
    
    def get_actions(self, session_id: Optional[str] = None) -> List[DefenseAction]:
        """Get defense actions, optionally filtered by session"""
        actions = list(self.actions.values())
        if session_id:
            actions = [a for a in actions if a.session_id == session_id]
        return actions
    
    def get_stats(self) -> DefenseStats:
        """Get defense statistics"""
        return DefenseStats(**self.system_metrics)
    
    async def _cleanup_old_actions(self):
        """Clean up old actions (older than 30 days)"""
        cutoff = datetime.now() - timedelta(days=30)
        to_remove = [
            action_id for action_id, action in self.actions.items()
            if datetime.fromisoformat(action.triggered_at) < cutoff
        ]
        
        for action_id in to_remove:
            del self.actions[action_id]
        
        logger.info(f"Cleaned up {len(to_remove)} old actions")
    
    async def _cleanup_cooldowns(self):
        """Clean up expired cooldowns"""
        now = datetime.now()
        expired = [
            key for key, time in self.cooldowns.items()
            if now - time > timedelta(hours=1)
        ]
        
        for key in expired:
            del self.cooldowns[key]
        
        logger.debug(f"Cleaned up {len(expired)} expired cooldowns")
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
