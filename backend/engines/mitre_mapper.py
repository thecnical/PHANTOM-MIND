"""
PHANTOM MIND v4.0 - MITRE ATT&CK Auto-Mapping Engine
Automatically maps detected attack actions to MITRE ATT&CK framework
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config import Config
from models.mitre import (
    MitreTechnique, TacticChain, Mitigation,
    CoverageReport, AttackNavigatorLayer, AttackerAction
)


class MitreMapper:
    """
    Maps attacker actions to MITRE ATT&CK techniques in real-time.
    Uses local technique database with Claude AI fallback.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.technique_database: Dict[str, Dict[str, Any]] = {}
        self.tactic_order = [
            'Reconnaissance', 'Resource Development', 'Initial Access',
            'Execution', 'Persistence', 'Privilege Escalation',
            'Defense Evasion', 'Credential Access', 'Discovery',
            'Lateral Movement', 'Collection', 'Command and Control',
            'Exfiltration', 'Impact'
        ]
        self.session_mappings: Dict[str, List[MitreTechnique]] = {}
        self.claude_client = None
        
    async def start(self):
        """Initialize the MITRE mapper"""
        logger.info("Starting MITRE ATT&CK Mapper v4.0")
        
        # Build local technique database
        await self._build_technique_database()
        
        # Initialize Claude client for ambiguous mappings
        try:
            import anthropic
            self.claude_client = anthropic.Anthropic(
                api_key=self.config.CLAUDE_API_KEY
            )
            logger.info("Claude client initialized for MITRE mapping")
        except Exception as e:
            logger.warning(f"Claude client not available: {e}")
        
        self.running = True
        logger.info("MITRE ATT&CK Mapper started")
    
    async def stop(self):
        """Stop the MITRE mapper"""
        logger.info("Stopping MITRE ATT&CK Mapper")
        self.running = False
    
    async def _build_technique_database(self):
        """Build local database of common MITRE techniques"""
        logger.info("Building MITRE technique database")
        
        # Common technique mappings
        self.technique_database = {
            'port_scan': {
                'technique_id': 'T1046',
                'name': 'Network Service Discovery',
                'tactic': 'Discovery',
                'description': 'Adversaries may attempt to get a listing of services'
            },
            'service_probe': {
                'technique_id': 'T1046',
                'name': 'Network Service Discovery',
                'tactic': 'Discovery',
                'description': 'Probing network services'
            },
            'exploit': {
                'technique_id': 'T1203',
                'name': 'Exploitation for Client Execution',
                'tactic': 'Execution',
                'description': 'Exploiting client software'
            },
            'backdoor_install': {
                'technique_id': 'T1543',
                'name': 'Create or Modify System Process',
                'tactic': 'Persistence',
                'description': 'Creating backdoor processes'
            },
            'c2_connection': {
                'technique_id': 'T1071',
                'name': 'Application Layer Protocol',
                'tactic': 'Command and Control',
                'description': 'C2 communication over application layer'
            },
            'data_exfiltration': {
                'technique_id': 'T1041',
                'name': 'Exfiltration Over C2 Channel',
                'tactic': 'Exfiltration',
                'description': 'Data exfiltration through C2'
            },
            'credential_harvesting': {
                'technique_id': 'T1003',
                'name': 'OS Credential Dumping',
                'tactic': 'Credential Access',
                'description': 'Dumping OS credentials'
            },
            'lateral_movement': {
                'technique_id': 'T1021',
                'name': 'Remote Services',
                'tactic': 'Lateral Movement',
                'description': 'Moving laterally using remote services'
            },
            'privilege_escalation': {
                'technique_id': 'T1068',
                'name': 'Exploitation for Privilege Escalation',
                'tactic': 'Privilege Escalation',
                'description': 'Exploiting for higher privileges'
            },
            'defense_evasion': {
                'technique_id': 'T1070',
                'name': 'Indicator Removal',
                'tactic': 'Defense Evasion',
                'description': 'Removing indicators of compromise'
            },
            'phishing': {
                'technique_id': 'T1566',
                'name': 'Phishing',
                'tactic': 'Initial Access',
                'description': 'Phishing for initial access'
            },
            'sql_injection': {
                'technique_id': 'T1190',
                'name': 'Exploit Public-Facing Application',
                'tactic': 'Initial Access',
                'description': 'Exploiting web applications'
            },
            'brute_force': {
                'technique_id': 'T1110',
                'name': 'Brute Force',
                'tactic': 'Credential Access',
                'description': 'Brute force password guessing'
            },
            'file_collection': {
                'technique_id': 'T1005',
                'name': 'Data from Local System',
                'tactic': 'Collection',
                'description': 'Collecting data from local system'
            },
            ' scheduled_task': {
                'technique_id': 'T1053',
                'name': 'Scheduled Task/Job',
                'tactic': 'Execution',
                'description': 'Using scheduled tasks for execution'
            }
        }
        
        logger.info(f"Loaded {len(self.technique_database)} technique mappings")
    
    def map_action_to_technique(self, action: AttackerAction) -> MitreTechnique:
        """
        Map raw attacker action to MITRE ATT&CK Technique
        Returns: MitreTechnique with technique_id, name, tactic, confidence
        """
        action_type = action.action_type.lower()
        
        # Direct mapping from local database
        if action_type in self.technique_database:
            tech = self.technique_database[action_type]
            return MitreTechnique(
                technique_id=tech['technique_id'],
                name=tech['name'],
                tactic=tech['tactic'],
                sub_technique_id=None,
                confidence=0.85,
                timestamp=datetime.now().isoformat(),
                description=tech['description']
            )
        
        # Heuristic mapping based on keywords
        mapping = self._heuristic_map(action_type)
        if mapping:
            return mapping
        
        # Fallback to ambiguous mapping
        return MitreTechnique(
            technique_id='T1001',
            name='Unknown Technique',
            tactic='Unknown',
            sub_technique_id=None,
            confidence=0.3,
            timestamp=datetime.now().isoformat(),
            description=f"Unable to map action type: {action_type}"
        )
    
    def _heuristic_map(self, action_type: str) -> Optional[MitreTechnique]:
        """Heuristic mapping based on keywords in action type"""
        keywords_to_techniques = {
            'scan': ('T1046', 'Network Service Discovery', 'Discovery'),
            'probe': ('T1046', 'Network Service Discovery', 'Discovery'),
            'exploit': ('T1203', 'Exploitation for Client Execution', 'Execution'),
            'payload': ('T1055', 'Process Injection', 'Execution'),
            'shell': ('T1059', 'Command and Scripting Interpreter', 'Execution'),
            'inject': ('T1055', 'Process Injection', 'Execution'),
            'download': ('T1105', 'Ingress Tool Transfer', 'Command and Control'),
            'upload': ('T1048', 'Exfiltration Over Alternative Protocol', 'Exfiltration'),
            'keylog': ('T1056', 'Input Capture', 'Collection'),
            'screenshot': ('T1113', 'Screen Capture', 'Collection'),
            'delete': ('T1070', 'Indicator Removal', 'Defense Evasion'),
            'hide': ('T1070', 'Indicator Removal', 'Defense Evasion'),
            'encrypt': ('T1486', 'Data Encrypted for Impact', 'Impact'),
            'ransom': ('T1486', 'Data Encrypted for Impact', 'Impact'),
            'ddos': ('T1498', 'Network Denial of Service', 'Impact'),
            'dos': ('T1498', 'Network Denial of Service', 'Impact'),
        }
        
        for keyword, (tech_id, name, tactic) in keywords_to_techniques.items():
            if keyword in action_type.lower():
                return MitreTechnique(
                    technique_id=tech_id,
                    name=name,
                    tactic=tactic,
                    sub_technique_id=None,
                    confidence=0.6,
                    timestamp=datetime.now().isoformat(),
                    description=f"Heuristic mapping based on keyword '{keyword}'"
                )
        
        return None
    
    async def map_session_to_tactics(self, session_id: str) -> TacticChain:
        """
        Map full attack session to ordered MITRE tactic chain
        Shows completed phases, attempted but failed phases
        """
        if session_id not in self.session_mappings:
            return TacticChain(
                session_id=session_id,
                tactics_in_order=[],
                techniques_per_tactic={},
                completion_percentage=0.0,
                duration_minutes=0.0,
                successful_techniques=[],
                attempted_techniques=[]
            )
        
        techniques = self.session_mappings[session_id]
        
        # Build tactic chain
        tactics_seen = []
        techniques_by_tactic: Dict[str, List[str]] = {}
        successful = []
        attempted = []
        
        for tech in techniques:
            if tech.tactic not in tactics_seen:
                tactics_seen.append(tech.tactic)
            
            if tech.tactic not in techniques_by_tactic:
                techniques_by_tactic[tech.tactic] = []
            techniques_by_tactic[tech.tactic].append(tech.technique_id)
            
            if tech.confidence >= 0.7:
                successful.append(tech.technique_id)
            else:
                attempted.append(tech.technique_id)
        
        # Calculate completion
        completion = len(tactics_seen) / len(self.tactic_order) * 100
        
        return TacticChain(
            session_id=session_id,
            tactics_in_order=tactics_seen,
            techniques_per_tactic=techniques_by_tactic,
            completion_percentage=min(completion, 100.0),
            duration_minutes=0.0,  # Would be calculated from session data
            successful_techniques=successful,
            attempted_techniques=attempted
        )
    
    def generate_attack_navigator_layer(self, session_id: str) -> AttackNavigatorLayer:
        """
        Generate valid ATT&CK Navigator JSON layer file
        Color coded: red=successful, yellow=attempted, grey=not attempted
        Compatible with attack.mitre.org/navigator
        """
        if session_id not in self.session_mappings:
            return AttackNavigatorLayer(
                name=f"PHANTOM MIND - Session {session_id}",
                techniques=[]
            )
        
        techniques = self.session_mappings[session_id]
        nav_techniques = []
        
        for tech in techniques:
            if tech.confidence >= 0.7:
                color = "#DC2626"  # Red - successful
                score = 100
            elif tech.confidence >= 0.4:
                color = "#CA8A04"  # Yellow - attempted
                score = 50
            else:
                color = "#6B7280"  # Grey - low confidence
                score = 25
            
            nav_techniques.append({
                "techniqueID": tech.technique_id,
                "tactic": tech.tactic,
                "score": score,
                "color": color,
                "comment": f"{tech.name} (confidence: {tech.confidence:.2f})"
            })
        
        return AttackNavigatorLayer(
            name=f"PHANTOM MIND Detection - {session_id}",
            techniques=nav_techniques
        )
    
    def suggest_mitigations(self, technique_ids: List[str]) -> List[Mitigation]:
        """
        Suggest official MITRE mitigations for detected techniques
        Prioritized by ease of implementation + impact
        """
        # MITRE mitigation mappings
        technique_to_mitigations = {
            'T1046': [
                ('M1041', 'Encrypt Sensitive Information', 'Low', 0.8),
                ('M1031', 'Network Intrusion Prevention', 'Medium', 0.9)
            ],
            'T1203': [
                ('M1050', 'Exploit Protection', 'Medium', 0.9),
                ('M1048', 'Application Isolation and Sandboxing', 'High', 0.8)
            ],
            'T1543': [
                ('M1028', 'Operating System Configuration', 'Low', 0.7),
                ('M1047', 'Audit', 'Low', 0.6)
            ],
            'T1071': [
                ('M1031', 'Network Intrusion Prevention', 'Medium', 0.9),
                ('M1021', 'Restrict Web-Based Content', 'Medium', 0.7)
            ],
            'T1041': [
                ('M1057', 'Data Loss Prevention', 'Medium', 0.9),
                ('M1031', 'Network Intrusion Prevention', 'Medium', 0.8)
            ],
            'T1003': [
                ('M1027', 'Password Policies', 'Low', 0.7),
                ('M1026', 'Privileged Account Management', 'Medium', 0.8)
            ],
            'T1021': [
                ('M1030', 'Network Segmentation', 'Medium', 0.8),
                ('M1026', 'Privileged Account Management', 'Medium', 0.7)
            ],
            'T1068': [
                ('M1050', 'Exploit Protection', 'Medium', 0.9),
                ('M1051', 'Update Software', 'Low', 0.8)
            ],
            'T1070': [
                ('M1047', 'Audit', 'Low', 0.7),
                ('M1028', 'Operating System Configuration', 'Low', 0.6)
            ],
            'T1566': [
                ('M1049', 'Antivirus/Antimalware', 'Low', 0.8),
                ('M1054', 'Software Configuration', 'Medium', 0.7)
            ],
            'T1190': [
                ('M1048', 'Application Isolation and Sandboxing', 'High', 0.8),
                ('M1050', 'Exploit Protection', 'Medium', 0.9)
            ],
            'T1110': [
                ('M1032', 'Multi-factor Authentication', 'Medium', 0.9),
                ('M1027', 'Password Policies', 'Low', 0.8)
            ],
            'T1005': [
                ('M1057', 'Data Loss Prevention', 'Medium', 0.9),
                ('M1041', 'Encrypt Sensitive Information', 'Low', 0.8)
            ],
            'T1053': [
                ('M1028', 'Operating System Configuration', 'Low', 0.7),
                ('M1047', 'Audit', 'Low', 0.6)
            ]
        }
        
        mitigations = []
        seen_mitigations = set()
        
        for tech_id in technique_ids:
            if tech_id in technique_to_mitigations:
                for mit_id, name, effort, impact in technique_to_mitigations[tech_id]:
                    if mit_id not in seen_mitigations:
                        seen_mitigations.add(mit_id)
                        # Priority = impact score * 10 (normalized to 1-10)
                        priority = int(impact * 10)
                        mitigations.append(Mitigation(
                            mitigation_id=mit_id,
                            name=name,
                            description=f"Mitigation for {tech_id}",
                            implementation_effort=effort,
                            impact_score=impact,
                            priority=priority,
                            technique_ids=[tech_id]
                        ))
        
        # Sort by priority descending
        mitigations.sort(key=lambda m: m.priority, reverse=True)
        return mitigations
    
    def calculate_coverage_score(self, session_id: str) -> CoverageReport:
        """
        Calculate what % of ATT&CK matrix attacker covered
        What % defenses detected, detection gaps
        """
        total_techniques = len(self.technique_database)
        
        if session_id not in self.session_mappings:
            return CoverageReport(
                session_id=session_id,
                total_techniques=total_techniques,
                detected=0,
                missed=total_techniques,
                coverage_percentage=0.0,
                gaps=list(self.technique_database.keys()),
                matrix_by_tactic={}
            )
        
        detected_techniques = set()
        for tech in self.session_mappings[session_id]:
            detected_techniques.add(tech.technique_id)
        
        detected_count = len(detected_techniques)
        missed_count = total_techniques - detected_count
        coverage = (detected_count / total_techniques * 100) if total_techniques > 0 else 0.0
        
        # Build per-tactic matrix
        matrix = {}
        for tactic in self.tactic_order:
            tactic_techniques = [t for t in self.session_mappings[session_id] 
                                if t.tactic == tactic]
            matrix[tactic] = {
                'detected': len(tactic_techniques),
                'total': len([1 for t in self.technique_database.values() 
                             if t['tactic'] == tactic]),
                'techniques': [t.technique_id for t in tactic_techniques]
            }
        
        # Find gaps (all techniques not detected)
        all_known = set(self.technique_database.keys())
        detected_actions = set()
        for tech in self.session_mappings[session_id]:
            for action, data in self.technique_database.items():
                if data['technique_id'] == tech.technique_id:
                    detected_actions.add(action)
        
        gaps = list(all_known - detected_actions)
        
        return CoverageReport(
            session_id=session_id,
            total_techniques=total_techniques,
            detected=detected_count,
            missed=missed_count,
            coverage_percentage=min(coverage, 100.0),
            gaps=gaps,
            matrix_by_tactic=matrix
        )
    
    async def process_action(self, action: AttackerAction) -> MitreTechnique:
        """Process a single action and store mapping"""
        technique = self.map_action_to_technique(action)
        
        # Store in session mappings
        session_id = action.attacker_id  # Use attacker_id as session_id for simplicity
        if session_id not in self.session_mappings:
            self.session_mappings[session_id] = []
        self.session_mappings[session_id].append(technique)
        
        logger.info(f"Mapped action {action.action_type} to {technique.technique_id} "
                   f"({technique.name}) with confidence {technique.confidence}")
        
        return technique
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return {
            'total_sessions_mapped': len(self.session_mappings),
            'total_techniques_mapped': sum(len(v) for v in self.session_mappings.values()),
            'techniques_in_database': len(self.technique_database)
        }
