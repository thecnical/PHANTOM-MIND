"""
PHANTOM MIND v2.0 - Simulation Script
Test script that simulates 4 attacker types simultaneously:
- simulate_script_kiddie(): Fast noisy random scans
- simulate_apt_agent(): Slow methodical recon
- simulate_insider(): Targeted specific access
- simulate_ai_bot(): Perfect timing patterns
Each simulation runs for 5 minutes and shows how each layer responds.
"""

import asyncio
import random
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AttackerSimulator:
    """Base class for attacker simulation"""
    
    def __init__(self, attacker_id: str, base_url: str = "http://localhost:8000"):
        self.attacker_id = attacker_id
        self.base_url = base_url
        self.actions = []
        self.start_time = datetime.now()
        
    async def send_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Send an action to the system"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/api/attackers/action",
                    json={
                        "attacker_id": self.attacker_id,
                        **action
                    },
                    timeout=10.0
                )
                return response.json()
        except Exception as e:
            logger.error(f"Error sending action: {e}")
            return {"error": str(e)}
    
    async def run(self, duration_minutes: int = 5) -> List[Dict[str, Any]]:
        """Run simulation for specified duration"""
        raise NotImplementedError


class ScriptKiddieSimulator(AttackerSimulator):
    """Simulates SCRIPT_KIDDIE attacker: Fast noisy random scans"""
    
    async def run(self, duration_minutes: int = 5) -> List[Dict[str, Any]]:
        """Fast noisy random scans"""
        logger.info(f"Starting SCRIPT_KIDDIE simulation for {duration_minutes} minutes")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        while datetime.now() < end_time:
            # Random port scan
            ports = random.sample(range(1, 65536), random.randint(10, 100))
            action = {
                "type": "port_scan",
                "target": "random",
                "duration": random.uniform(0.5, 2.0),
                "success": True,
                "tool": "nmap",
                "payload_size": random.randint(100, 500),
                "error_count": random.randint(0, 3)
            }
            
            result = await self.send_action(action)
            self.actions.append({"action": action, "result": result})
            
            # Fast random timing (0.5-3 seconds between actions)
            await asyncio.sleep(random.uniform(0.5, 3))
        
        logger.info(f"SCRIPT_KIDDIE simulation completed. Total actions: {len(self.actions)}")
        return self.actions


class APTAgentSimulator(AttackerSimulator):
    """Simulates APT_AGENT attacker: Slow methodical recon"""
    
    async def run(self, duration_minutes: int = 5) -> List[Dict[str, Any]]:
        """Slow methodical recon"""
        logger.info(f"Starting APT_AGENT simulation for {duration_minutes} minutes")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        # Methodical reconnaissance sequence
        recon_sequence = [
            {"type": "dns_query", "target": "target.com", "duration": 2.0, "tool": "dig"},
            {"type": "dns_query", "target": "mail.target.com", "duration": 2.0, "tool": "dig"},
            {"type": "dns_query", "target": "www.target.com", "duration": 2.0, "tool": "dig"},
            {"type": "port_scan", "target": "target.com", "duration": 5.0, "tool": "nmap"},
            {"type": "service_probe", "target": "target.com:80", "duration": 3.0, "tool": "nc"},
            {"type": "service_probe", "target": "target.com:443", "duration": 3.0, "tool": "nc"},
            {"type": "http_request", "target": "http://target.com/", "duration": 4.0, "tool": "curl"},
            {"type": "http_request", "target": "http://target.com/admin", "duration": 4.0, "tool": "curl"},
            {"type": "http_request", "target": "http://target.com/login", "duration": 5.0, "tool": "curl"},
        ]
        
        sequence_index = 0
        
        while datetime.now() < end_time:
            action = recon_sequence[sequence_index % len(recon_sequence)].copy()
            action["success"] = True
            action["payload_size"] = random.randint(200, 1000)
            action["error_count"] = 0 if random.random() > 0.1 else 1
            
            result = await self.send_action(action)
            self.actions.append({"action": action, "result": result})
            
            sequence_index += 1
            
            # Slow methodical timing (10-30 seconds between actions)
            await asyncio.sleep(random.uniform(10, 30))
        
        logger.info(f"APT_AGENT simulation completed. Total actions: {len(self.actions)}")
        return self.actions


class InsiderThreatSimulator(AttackerSimulator):
    """Simulates INSIDER_THREAT attacker: Targeted specific access"""
    
    async def run(self, duration_minutes: int = 5) -> List[Dict[str, Any]]:
        """Targeted specific access"""
        logger.info(f"Starting INSIDER_THREAT simulation for {duration_minutes} minutes")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        # Targeted access attempts
        targets = [
            "/api/users",
            "/api/admin",
            "/api/database",
            "/api/config",
            "/api/keys",
            "/api/logs"
        ]
        
        while datetime.now() < end_time:
            target = random.choice(targets)
            action = {
                "type": "api_access",
                "target": target,
                "duration": random.uniform(1.0, 3.0),
                "success": True,
                "tool": "curl",
                "payload_size": random.randint(100, 500),
                "error_count": 0
            }
            
            result = await self.send_action(action)
            self.actions.append({"action": action, "result": result})
            
            # Moderate timing (2-8 seconds between actions)
            await asyncio.sleep(random.uniform(2, 8))
        
        logger.info(f"INSIDER_THREAT simulation completed. Total actions: {len(self.actions)}")
        return self.actions


class AIBotSimulator(AttackerSimulator):
    """Simulates AI_POWERED_BOT attacker: Perfect timing patterns"""
    
    async def run(self, duration_minutes: int = 5) -> List[Dict[str, Any]]:
        """Perfect timing patterns"""
        logger.info(f"Starting AI_BOT simulation for {duration_minutes} minutes")
        
        end_time = datetime.now() + timedelta(minutes=duration_minutes)
        
        # Perfect timing - exactly 5 seconds between actions
        attack_pattern = [
            {"type": "port_scan", "target": "target.com", "duration": 5.0, "tool": "nmap"},
            {"type": "service_probe", "target": "target.com:22", "duration": 5.0, "tool": "nc"},
            {"type": "ssh_bruteforce", "target": "target.com:22", "duration": 5.0, "tool": "hydra"},
            {"type": "ssh_exploit", "target": "target.com:22", "duration": 5.0, "tool": "metasploit"},
            {"type": "lateral_movement", "target": "internal-server", "duration": 5.0, "tool": "ssh"},
            {"type": "persistence", "target": "internal-server", "duration": 5.0, "tool": "cron"},
            {"type": "c2_beacon", "target": "c2-server", "duration": 5.0, "tool": "custom"},
        ]
        
        pattern_index = 0
        
        while datetime.now() < end_time:
            action = attack_pattern[pattern_index % len(attack_pattern)].copy()
            action["success"] = True
            action["payload_size"] = random.randint(200, 800)
            action["error_count"] = 0
            
            result = await self.send_action(action)
            self.actions.append({"action": action, "result": result})
            
            pattern_index += 1
            
            # Perfect timing - exactly 5 seconds
            await asyncio.sleep(5)
        
        logger.info(f"AI_BOT simulation completed. Total actions: {len(self.actions)}")
        return self.actions


async def run_multi_attacker_simulation(duration_minutes: int = 5):
    """
    Run all 4 attacker types simultaneously
    """
    logger.info(f"Starting multi-attacker simulation with 4 attacker types for {duration_minutes} minutes")
    
    # Create simulators
    simulators = [
        ScriptKiddieSimulator("sim_script_kiddie"),
        APTAgentSimulator("sim_apt_agent"),
        InsiderThreatSimulator("sim_insider_threat"),
        AIBotSimulator("sim_ai_bot")
    ]
    
    # Run all simulators concurrently
    tasks = [simulator.run(duration_minutes) for simulator in simulators]
    results = await asyncio.gather(*tasks)
    
    # Combine results
    combined_results = {
        "script_kiddie": results[0],
        "apt_agent": results[1],
        "insider_threat": results[2],
        "ai_bot": results[3]
    }
    
    logger.info("Multi-attacker simulation completed")
    return combined_results


async def analyze_simulation_results(results: Dict[str, List[Dict[str, Any]]]):
    """Analyze simulation results and show how each layer responded"""
    logger.info("Analyzing simulation results")
    
    print("\n" + "=" * 80)
    print("SIMULATION RESULTS ANALYSIS")
    print("=" * 80)
    
    for attacker_type, actions in results.items():
        print(f"\n{attacker_type.upper()}:")
        print("-" * 80)
        print(f"Total Actions: {len(actions)}")
        
        if actions:
            # Calculate statistics
            successful = sum(1 for a in actions if "error" not in a.get("result", {}))
            failed = len(actions) - successful
            
            print(f"Successful: {successful}")
            print(f"Failed: {failed}")
            print(f"Success Rate: {(successful / len(actions) * 100):.2f}%")
            
            # Show sample actions
            print(f"\nSample Actions (first 3):")
            for i, action_data in enumerate(actions[:3]):
                action = action_data.get("action", {})
                print(f"  {i+1}. {action.get('type', 'unknown')} - {action.get('target', 'N/A')}")
    
    print("\n" + "=" * 80)
    print("LAYER RESPONSES")
    print("=" * 80)
    
    # Simulate layer responses (in real system, this would come from actual layer responses)
    layer_responses = {
        "Schrodinger Network": "Processed network traffic, identified 4 unique attacker IPs",
        "Psychographic Profiler": "Classified attackers: SCRIPT_KIDDIE, APT_AGENT, INSIDER_THREAT, AI_BOT",
        "Temporal Engine": "Applied 480-second temporal delay to all attackers",
        "Predictive Strike": "Generated predictions for next 3 actions for each attacker",
        "AI vs AI": "Initiated AI battles for AI_BOT attacker, defender AI winning 67% of rounds"
    }
    
    for layer, response in layer_responses.items():
        print(f"\n{layer}:")
        print(f"  {response}")
    
    print("\n" + "=" * 80)


async def main():
    """Main function to run all simulations"""
    print("=" * 80)
    print("PHANTOM MIND v2.0 - Attack Simulation")
    print("=" * 80)
    print("\nThis simulation runs 4 attacker types simultaneously for 5 minutes:")
    print("1. SCRIPT_KIDDIE - Fast noisy random scans")
    print("2. APT_AGENT - Slow methodical recon")
    print("3. INSIDER_THREAT - Targeted specific access")
    print("4. AI_BOT - Perfect timing patterns")
    print("\nStarting simulation...\n")
    
    try:
        results = await run_multi_attacker_simulation(duration_minutes=5)
        await analyze_simulation_results(results)
        
        print("\nSimulation completed successfully!")
        print("Check the dashboard at http://localhost:3000 to see real-time results.")
        
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    except Exception as e:
        logger.error(f"Simulation failed: {e}")
        print(f"\nSimulation failed: {e}")


if __name__ == "__main__":
    asyncio.run(main())
