"""
PHANTOM MIND v3.0 - Deep Detection Engine
Sub-100ms packet-level fingerprinting for attack detection
"""

import asyncio
import uuid
import hashlib
import statistics
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config import Config


class TimingProfile(BaseModel):
    """Timing analysis of attacker packets"""
    is_automated: bool = Field(description="Whether traffic is automated")
    is_ai_driven: bool = Field(description="Whether traffic is AI-driven")
    inter_arrival_variance_ms: float = Field(description="Variance in packet timing")
    burstiness_score: float = Field(description="Burstiness score 0.0-1.0")
    avg_packet_interval_ms: float = Field(description="Average interval between packets")
    classification: str = Field(description="HUMAN/AUTOMATED/AI_BOT")


class ToolSignature(BaseModel):
    """Fingerprint of attacker's tool"""
    tool_name: str = Field(description="Identified tool name")
    confidence: float = Field(description="Tool identification confidence")
    header_anomalies: List[str] = Field(description="Detected header anomalies")
    payload_entropy: float = Field(description="Payload entropy score")
    signature_hash: str = Field(description="Tool signature hash")


class KillChainPhase(BaseModel):
    """Current phase in MITRE ATT&CK kill chain"""
    phase: str = Field(description="Kill chain phase")
    confidence: float = Field(description="Phase confidence")
    previous_phases: List[str] = Field(description="Previously observed phases")
    next_phases: List[str] = Field(description="Likely next phases")


class IOC(BaseModel):
    """Indicator of Compromise - STIX 2.1 compatible"""
    id: str = Field(description="STIX ID")
    type: str = Field(default="indicator", description="STIX type")
    pattern: str = Field(description="STIX pattern")
    valid_from: str = Field(description="Valid from timestamp")
    labels: List[str] = Field(default_factory=list, description="STIX labels")
    created: str = Field(description="Creation timestamp")
    modified: str = Field(description="Last modified timestamp")
    ip_address: Optional[str] = Field(None, description="Attacker IP")
    user_agent: Optional[str] = Field(None, description="User agent string")
    timing_hash: Optional[str] = Field(None, description="Timing profile hash")
    tool_guess: Optional[str] = Field(None, description="Identified tool")
    confidence: float = Field(default=0.5, description="IOC confidence")


class DeepDetectionEngine:
    """
    Sub-100ms detection using packet-level fingerprinting
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.timing_cache: Dict[str, TimingProfile] = {}
        self.tool_cache: Dict[str, ToolSignature] = {}
        self.kill_chain_history: Dict[str, List[KillChainPhase]] = {}
        self.system_metrics = {
            'packets_analyzed': 0,
            'detections_made': 0,
            'avg_detection_time_ms': 0,
            'tools_identified': 0,
            'ioc_generated': 0
        }
        
        # Known tool signatures
        self.tool_signatures = {
            'nmap': {
                'headers': ['User-Agent: Nmap Scripting Engine'],
                'payload_patterns': [b'Nmap'],
                'entropy_range': (3.0, 5.0)
            },
            'masscan': {
                'headers': ['masscan'],
                'payload_patterns': [b'masscan'],
                'entropy_range': (4.0, 6.0)
            },
            'metasploit': {
                'headers': ['Metasploit', 'msf'],
                'payload_patterns': [b'\xfc\xe8', b'\x90\x90'],
                'entropy_range': (7.0, 8.0)
            },
            'burpsuite': {
                'headers': ['Burp'],
                'payload_patterns': [b'burp'],
                'entropy_range': (2.0, 4.0)
            },
            'sqlmap': {
                'headers': ['sqlmap'],
                'payload_patterns': [b'UNION SELECT', b'OR 1=1'],
                'entropy_range': (3.0, 5.0)
            },
            'nuclei': {
                'headers': ['nuclei'],
                'payload_patterns': [b'nuclei'],
                'entropy_range': (3.0, 5.0)
            }
        }
        
        # Kill chain phases
        self.kill_chain_phases = [
            'RECON', 'WEAPONIZE', 'DELIVER', 'EXPLOIT', 
            'INSTALL', 'C2', 'EXFILTRATE'
        ]
        
    async def start(self):
        """Initialize the deep detection engine"""
        logger.info("Starting Deep Detection Engine")
        self.running = True
        logger.info("Deep Detection Engine started")
    
    async def stop(self):
        """Stop the deep detection engine"""
        logger.info("Stopping Deep Detection Engine")
        self.running = False
        logger.info("Deep Detection Engine stopped")
    
    def analyze_packet_timing(self, timestamps: List[float]) -> TimingProfile:
        """
        Analyze packet timing to detect human vs automated vs AI-driven traffic
        <2ms variance = automated, <0.1ms = AI bot
        """
        if len(timestamps) < 2:
            return TimingProfile(
                is_automated=False,
                is_ai_driven=False,
                inter_arrival_variance_ms=0.0,
                burstiness_score=0.0,
                avg_packet_interval_ms=0.0,
                classification="INSUFFICIENT_DATA"
            )
        
        # Calculate inter-arrival times
        inter_arrivals = [timestamps[i+1] - timestamps[i] for i in range(len(timestamps)-1)]
        inter_arrivals_ms = [t * 1000 for t in inter_arrivals]
        
        # Calculate variance
        if len(inter_arrivals_ms) > 1:
            variance = statistics.variance(inter_arrivals_ms)
        else:
            variance = 0.0
        
        # Calculate burstiness (ratio of max to mean)
        avg_interval = statistics.mean(inter_arrivals_ms) if inter_arrivals_ms else 0.0
        if avg_interval > 0:
            burstiness = max(inter_arrivals_ms) / avg_interval
            burstiness_score = min(burstiness / 10.0, 1.0)  # Normalize to 0-1
        else:
            burstiness_score = 0.0
        
        # Classification
        is_automated = variance < 2.0
        is_ai_driven = variance < 0.1
        
        if is_ai_driven:
            classification = "AI_BOT"
        elif is_automated:
            classification = "AUTOMATED"
        else:
            classification = "HUMAN"
        
        timing_profile = TimingProfile(
            is_automated=is_automated,
            is_ai_driven=is_ai_driven,
            inter_arrival_variance_ms=variance,
            burstiness_score=burstiness_score,
            avg_packet_interval_ms=avg_interval,
            classification=classification
        )
        
        self.system_metrics['packets_analyzed'] += len(timestamps)
        
        return timing_profile
    
    def fingerprint_tool_signature(self, headers: Dict[str, str], payload: bytes) -> ToolSignature:
        """
        Identify tool from headers and payload
        """
        header_anomalies = []
        tool_name = "UNKNOWN"
        confidence = 0.0
        
        # Check headers against known signatures
        for tool, sig in self.tool_signatures.items():
            header_match = False
            for expected_header in sig['headers']:
                for header_name, header_value in headers.items():
                    if expected_header.lower() in header_value.lower():
                        header_match = True
                        header_anomalies.append(f"{header_name}: {header_value}")
                        break
            
            if header_match:
                tool_name = tool
                confidence = 0.7
                break
        
        # Calculate payload entropy
        payload_entropy = self._calculate_entropy(payload)
        
        # Refine tool identification based on entropy
        for tool, sig in self.tool_signatures.items():
            if sig['entropy_range'][0] <= payload_entropy <= sig['entropy_range'][1]:
                if tool_name == "UNKNOWN" or confidence < 0.8:
                    tool_name = tool
                    confidence = max(confidence, 0.6)
        
        # Generate signature hash
        signature_hash = hashlib.sha256(
            f"{tool_name}:{payload_entropy:.2f}:{','.join(header_anomalies)}".encode()
        ).hexdigest()
        
        tool_signature = ToolSignature(
            tool_name=tool_name,
            confidence=confidence,
            header_anomalies=header_anomalies,
            payload_entropy=payload_entropy,
            signature_hash=signature_hash
        )
        
        if tool_name != "UNKNOWN":
            self.system_metrics['tools_identified'] += 1
        
        return tool_signature
    
    def _calculate_entropy(self, data: bytes) -> float:
        """Calculate Shannon entropy of payload"""
        if not data:
            return 0.0
        
        byte_counts = [0] * 256
        for byte in data:
            byte_counts[byte] += 1
        
        entropy = 0.0
        length = len(data)
        for count in byte_counts:
            if count > 0:
                probability = count / length
                entropy -= probability * (probability.bit_length() - 1)  # log2 approximation
        
        return entropy
    
    def detect_attack_phase(self, action_sequence: List[Dict[str, Any]]) -> KillChainPhase:
        """
        Detect current kill chain phase from action sequence
        Uses sliding window of last 50 actions
        """
        if not action_sequence:
            return KillChainPhase(
                phase="UNKNOWN",
                confidence=0.0,
                previous_phases=[],
                next_phases=self.kill_chain_phases
            )
        
        # Use last 50 actions
        recent_actions = action_sequence[-50:] if len(action_sequence) > 50 else action_sequence
        
        # Analyze actions to determine phase
        action_types = [action.get('type', 'unknown') for action in recent_actions]
        
        # Simple heuristic-based phase detection
        phase = "RECON"
        confidence = 0.5
        
        if any('scan' in t.lower() or 'probe' in t.lower() for t in action_types):
            phase = "RECON"
            confidence = 0.8
        elif any('exploit' in t.lower() or 'payload' in t.lower() for t in action_types):
            phase = "EXPLOIT"
            confidence = 0.8
        elif any('c2' in t.lower() or 'command' in t.lower() for t in action_types):
            phase = "C2"
            confidence = 0.8
        elif any('exfil' in t.lower() or 'download' in t.lower() for t in action_types):
            phase = "EXFILTRATE"
            confidence = 0.8
        elif any('deliver' in t.lower() or 'drop' in t.lower() for t in action_types):
            phase = "DELIVER"
            confidence = 0.7
        
        # Determine previous and next phases
        current_index = self.kill_chain_phases.index(phase) if phase in self.kill_chain_phases else 0
        previous_phases = self.kill_chain_phases[:current_index]
        next_phases = self.kill_chain_phases[current_index+1:]
        
        kill_chain_phase = KillChainPhase(
            phase=phase,
            confidence=confidence,
            previous_phases=previous_phases,
            next_phases=next_phases
        )
        
        return kill_chain_phase
    
    def calculate_threat_score(self, attacker_id: str, timing_profile: TimingProfile, 
                             tool_signature: ToolSignature, kill_chain: KillChainPhase) -> float:
        """
        Calculate combined threat score (0.0 = noise, 1.0 = active APT)
        Updates every 500ms
        """
        # Base score from timing
        timing_score = 0.3 if timing_profile.is_automated else 0.1
        if timing_profile.is_ai_driven:
            timing_score = 0.6
        
        # Tool signature score
        tool_score = tool_signature.confidence * 0.3
        
        # Kill chain phase score
        phase_scores = {
            'RECON': 0.2,
            'WEAPONIZE': 0.3,
            'DELIVER': 0.4,
            'EXPLOIT': 0.7,
            'INSTALL': 0.8,
            'C2': 0.9,
            'EXFILTRATE': 1.0,
            'UNKNOWN': 0.1
        }
        phase_score = phase_scores.get(kill_chain.phase, 0.1) * kill_chain.confidence
        
        # Combined score
        threat_score = (timing_score * 0.3) + (tool_score * 0.3) + (phase_score * 0.4)
        
        return min(threat_score, 1.0)
    
    def generate_ioc(self, attacker_id: str, ip_address: str, user_agent: str, 
                    timing_hash: str, tool_guess: str, confidence: float) -> IOC:
        """
        Generate STIX 2.1 compatible IOC
        """
        # Generate STIX ID
        stix_id = f"indicator--{uuid.uuid4()}"
        
        # Build STIX pattern
        pattern_parts = []
        if ip_address:
            pattern_parts.append(f"[network-traffic:src_ref.value = '{ip_address}']")
        if user_agent:
            pattern_parts.append(f"[network-traffic:extensions.'http-request-ext'.request_header.'User-Agent' = '{user_agent}']")
        
        pattern = " AND ".join(pattern_parts) if pattern_parts else "[network-traffic:src_ref.value = 'unknown']"
        
        now = datetime.now().isoformat()
        
        ioc = IOC(
            id=stix_id,
            type="indicator",
            pattern=pattern,
            valid_from=now,
            labels=["malicious-activity", "attack-pattern"],
            created=now,
            modified=now,
            ip_address=ip_address,
            user_agent=user_agent,
            timing_hash=timing_hash,
            tool_guess=tool_guess,
            confidence=confidence
        )
        
        self.system_metrics['ioc_generated'] += 1
        
        return ioc
    
    async def analyze_attacker(self, attacker_id: str, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Complete analysis of attacker events
        Returns timing profile, tool signature, kill chain phase, threat score, and IOC
        """
        start_time = datetime.now()
        
        # Extract timestamps
        timestamps = [event.get('timestamp', 0) for event in events if event.get('timestamp')]
        
        # Analyze timing
        timing_profile = self.analyze_packet_timing(timestamps)
        self.timing_cache[attacker_id] = timing_profile
        
        # Extract headers and payload from first event
        headers = events[0].get('headers', {}) if events else {}
        payload = events[0].get('payload', b'') if events else b''
        if isinstance(payload, str):
            payload = payload.encode()
        
        # Fingerprint tool
        tool_signature = self.fingerprint_tool_signature(headers, payload)
        self.tool_cache[attacker_id] = tool_signature
        
        # Detect kill chain phase
        kill_chain_phase = self.detect_attack_phase(events)
        if attacker_id not in self.kill_chain_history:
            self.kill_chain_history[attacker_id] = []
        self.kill_chain_history[attacker_id].append(kill_chain_phase)
        
        # Calculate threat score
        threat_score = self.calculate_threat_score(
            attacker_id, timing_profile, tool_signature, kill_chain_phase
        )
        
        # Generate IOC if threat score is high enough
        ioc = None
        if threat_score > 0.5:
            timing_hash = hashlib.sha256(str(timing_profile.model_dump()).encode()).hexdigest()
            ip_address = events[0].get('ip_address', 'unknown') if events else 'unknown'
            user_agent = headers.get('User-Agent', 'unknown')
            
            ioc = self.generate_ioc(
                attacker_id=attacker_id,
                ip_address=ip_address,
                user_agent=user_agent,
                timing_hash=timing_hash,
                tool_guess=tool_signature.tool_name,
                confidence=threat_score
            )
        
        detection_time = (datetime.now() - start_time).total_seconds() * 1000
        self.system_metrics['detections_made'] += 1
        self.system_metrics['avg_detection_time_ms'] = (
            (self.system_metrics['avg_detection_time_ms'] * (self.system_metrics['detections_made'] - 1) + detection_time) /
            self.system_metrics['detections_made']
        )
        
        return {
            'attacker_id': attacker_id,
            'timing_profile': timing_profile.model_dump(),
            'tool_signature': tool_signature.model_dump(),
            'kill_chain_phase': kill_chain_phase.model_dump(),
            'threat_score': threat_score,
            'ioc': ioc.model_dump() if ioc else None,
            'detection_time_ms': detection_time
        }
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
