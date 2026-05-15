"""
PHANTOM MIND v5.0 - Orchestrator
Main Python file that starts all engine layers as async tasks,
manages shared state between layers, routes data, and handles failures gracefully.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from config import Config
from engines.schrodinger_network import SchrodingerNetwork
from engines.psychographic_profiler import PsychographicProfiler
from engines.temporal_engine import TemporalEngine
from engines.predictive_strike import PredictiveStrike
from engines.ai_vs_ai import AIvsAI
from engines.phantom_brain import PhantomBrain
from engines.multi_model_brain import MultiModelBrain
from engines.deep_detection import DeepDetectionEngine
from engines.advanced_deception import AdvancedDeceptionEngine
from engines.honeytoken_manager import HoneytokenManager
from engines.mitre_mapper import MitreMapper
from engines.siem_integration import SIEMIntegration
from engines.tenant_manager import TenantManager
from engines.report_generator import ReportGenerator
from engines.threat_intel import ThreatIntelligenceEngine
from engines.autonomous_defense import AutonomousDefenseEngine
from engines.ai_assistant import AIAssistantEngine
from engines.compliance_engine import ComplianceEngine

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PhantomOrchestrator:
    """
    Orchestrates all engine layers and manages data flow between them.
    PHANTOM MIND v5.0 Architecture:
    - Layer 1: Schrodinger Network
    - Layer 2: Psychographic Profiler
    - Layer 3: Temporal Engine
    - Layer 4: Predictive Strike
    - Layer 5: AI vs AI
    - v3.0 Additions: Multi-Model Brain, Deep Detection, Advanced Deception, Honeytoken Manager
    - v4.0 Additions: MITRE Mapper, SIEM Integration, Tenant Manager, Report Generator
    - v5.0 Additions: Threat Intelligence, Autonomous Defense, AI Assistant, Compliance Engine
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.layers = {}
        self.shared_state = {
            'attackers': {},
            'profiles': {},
            'predictions': {},
            'alerts': [],
            'ai_battle': {},
            'temporal_status': {},
            'network_status': {},
            'system_metrics': {}
        }
        self.running = False
        self.layer_tasks = {}
        
    async def initialize(self):
        """Initialize all engine layers"""
        logger.info("Initializing PHANTOM MIND v3.0 Orchestrator")
        
        try:
            # Initialize Layer 1: Schrodinger Network
            if self.config.ENABLE_SCHRODINGER:
                self.layers['schrodinger'] = SchrodingerNetwork(self.config)
                await self.layers['schrodinger'].start()
                logger.info("Layer 1 (Schrodinger Network) initialized")
            
            # Initialize Layer 2: Psychographic Profiler
            if self.config.ENABLE_PSYCHOGRAPHIC:
                self.layers['psychographic'] = PsychographicProfiler(self.config)
                await self.layers['psychographic'].start()
                logger.info("Layer 2 (Psychographic Profiler) initialized")
            
            # Initialize Layer 3: Temporal Engine
            if self.config.ENABLE_TEMPORAL:
                self.layers['temporal'] = TemporalEngine(self.config)
                await self.layers['temporal'].start()
                logger.info("Layer 3 (Temporal Engine) initialized")
            
            # Initialize Layer 4: Predictive Strike
            if self.config.ENABLE_PREDICTIVE:
                self.layers['predictive'] = PredictiveStrike(self.config)
                await self.layers['predictive'].start()
                logger.info("Layer 4 (Predictive Strike) initialized")
            
            # Initialize Layer 5: AI vs AI
            if self.config.ENABLE_AI_VS_AI:
                self.layers['ai_vs_ai'] = AIvsAI(self.config)
                await self.layers['ai_vs_ai'].start()
                logger.info("Layer 5 (AI vs AI) initialized")
            
            # Initialize Phantom Brain (central AI)
            if self.config.ENABLE_BRAIN:
                self.layers['brain'] = PhantomBrain(self.config)
                await self.layers['brain'].start()
                logger.info("Phantom Brain initialized")
            
            # v3.0: Initialize Multi-Model Brain (3-stage AI decision chain)
            if self.config.ENABLE_BRAIN:
                self.layers['multi_model_brain'] = MultiModelBrain(self.config)
                await self.layers['multi_model_brain'].start()
                logger.info("Multi-Model Brain v3.0 initialized")
            
            # v3.0: Initialize Deep Detection Engine (sub-100ms detection)
            self.layers['deep_detection'] = DeepDetectionEngine(self.config)
            await self.layers['deep_detection'].start()
            logger.info("Deep Detection Engine v3.0 initialized")
            
            # v3.0: Initialize Advanced Deception Engine (fake OS/network/data)
            self.layers['advanced_deception'] = AdvancedDeceptionEngine(self.config)
            await self.layers['advanced_deception'].start()
            logger.info("Advanced Deception Engine v3.0 initialized")
            
            # v3.0: Initialize Honeytoken Manager (tracks all honeytokens)
            self.layers['honeytoken_manager'] = HoneytokenManager(self.config)
            await self.layers['honeytoken_manager'].start()
            logger.info("Honeytoken Manager v3.0 initialized")
            
            # v4.0: Initialize MITRE ATT&CK Mapper
            self.layers['mitre_mapper'] = MitreMapper(self.config)
            await self.layers['mitre_mapper'].start()
            logger.info("MITRE Mapper v4.0 initialized")
            
            # v4.0: Initialize SIEM Integration
            self.layers['siem_integration'] = SIEMIntegration(self.config)
            await self.layers['siem_integration'].start()
            logger.info("SIEM Integration v4.0 initialized")
            
            # v4.0: Initialize Tenant Manager
            self.layers['tenant_manager'] = TenantManager(self.config)
            await self.layers['tenant_manager'].start()
            logger.info("Tenant Manager v4.0 initialized")
            
            # v4.0: Initialize Report Generator
            self.layers['report_generator'] = ReportGenerator(self.config)
            await self.layers['report_generator'].start()
            logger.info("Report Generator v4.0 initialized")
            
            # v5.0: Initialize Threat Intelligence Engine
            self.layers['threat_intel'] = ThreatIntelligenceEngine(self.config)
            await self.layers['threat_intel'].start()
            logger.info("Threat Intelligence Engine v5.0 initialized")
            
            # v5.0: Initialize Autonomous Defense Engine
            if self.config.ENABLE_AUTONOMOUS_DEFENSE:
                self.layers['autonomous_defense'] = AutonomousDefenseEngine(self.config)
                await self.layers['autonomous_defense'].start()
                logger.info("Autonomous Defense Engine v5.0 initialized")
            
            # v5.0: Initialize AI Assistant Engine
            if self.config.ENABLE_AI_ASSISTANT:
                self.layers['ai_assistant'] = AIAssistantEngine(self.config)
                await self.layers['ai_assistant'].start()
                logger.info("AI Assistant Engine v5.0 initialized")
            
            # v5.0: Initialize Compliance Engine
            if self.config.ENABLE_COMPLIANCE_ENGINE:
                self.layers['compliance_engine'] = ComplianceEngine(self.config)
                await self.layers['compliance_engine'].start()
                logger.info("Compliance Engine v5.0 initialized")
            
            logger.info("All layers initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize layers: {e}")
            return False
    
    async def start_layer_tasks(self):
        """Start all layer tasks"""
        logger.info("Starting layer tasks")
        
        try:
            # Start each layer's main task
            if 'schrodinger' in self.layers:
                self.layer_tasks['schrodinger'] = asyncio.create_task(
                    self._run_schrodinger_layer()
                )
            
            if 'psychographic' in self.layers:
                self.layer_tasks['psychographic'] = asyncio.create_task(
                    self._run_psychographic_layer()
                )
            
            if 'temporal' in self.layers:
                self.layer_tasks['temporal'] = asyncio.create_task(
                    self._run_temporal_layer()
                )
            
            if 'predictive' in self.layers:
                self.layer_tasks['predictive'] = asyncio.create_task(
                    self._run_predictive_layer()
                )
            
            if 'ai_vs_ai' in self.layers:
                self.layer_tasks['ai_vs_ai'] = asyncio.create_task(
                    self._run_ai_vs_ai_layer()
                )
            
            if 'brain' in self.layers:
                self.layer_tasks['brain'] = asyncio.create_task(
                    self._run_brain_layer()
                )
            
            # v3.0: Start Multi-Model Brain task
            if 'multi_model_brain' in self.layers:
                self.layer_tasks['multi_model_brain'] = asyncio.create_task(
                    self._run_multi_model_brain_layer()
                )
            
            # v3.0: Start Deep Detection task
            if 'deep_detection' in self.layers:
                self.layer_tasks['deep_detection'] = asyncio.create_task(
                    self._run_deep_detection_layer()
                )
            
            # v3.0: Start Advanced Deception task
            if 'advanced_deception' in self.layers:
                self.layer_tasks['advanced_deception'] = asyncio.create_task(
                    self._run_advanced_deception_layer()
                )
            
            # v3.0: Start Honeytoken Manager task
            if 'honeytoken_manager' in self.layers:
                self.layer_tasks['honeytoken_manager'] = asyncio.create_task(
                    self._run_honeytoken_manager_layer()
                )
            
            # v4.0: Start MITRE Mapper task
            if 'mitre_mapper' in self.layers:
                self.layer_tasks['mitre_mapper'] = asyncio.create_task(
                    self._run_mitre_mapper_layer()
                )
            
            # v4.0: Start SIEM Integration task
            if 'siem_integration' in self.layers:
                self.layer_tasks['siem_integration'] = asyncio.create_task(
                    self._run_siem_integration_layer()
                )
            
            # v4.0: Start Tenant Manager task
            if 'tenant_manager' in self.layers:
                self.layer_tasks['tenant_manager'] = asyncio.create_task(
                    self._run_tenant_manager_layer()
                )
            
            # v4.0: Start Report Generator task
            if 'report_generator' in self.layers:
                self.layer_tasks['report_generator'] = asyncio.create_task(
                    self._run_report_generator_layer()
                )
            
            # v5.0: Start Threat Intelligence task
            if 'threat_intel' in self.layers:
                self.layer_tasks['threat_intel'] = asyncio.create_task(
                    self._run_threat_intel_layer()
                )
            
            # v5.0: Start Autonomous Defense task
            if 'autonomous_defense' in self.layers:
                self.layer_tasks['autonomous_defense'] = asyncio.create_task(
                    self._run_autonomous_defense_layer()
                )
            
            # v5.0: Start AI Assistant task
            if 'ai_assistant' in self.layers:
                self.layer_tasks['ai_assistant'] = asyncio.create_task(
                    self._run_ai_assistant_layer()
                )
            
            # v5.0: Start Compliance Engine task
            if 'compliance_engine' in self.layers:
                self.layer_tasks['compliance_engine'] = asyncio.create_task(
                    self._run_compliance_engine_layer()
                )
            
            logger.info("All layer tasks started")
            
        except Exception as e:
            logger.error(f"Failed to start layer tasks: {e}")
    
    async def _run_schrodinger_layer(self):
        """Run Schrodinger Network layer task"""
        logger.info("Schrodinger Network layer task started")
        while self.running:
            try:
                # Process network traffic
                network_data = await self.layers['schrodinger'].process_traffic()
                
                # Update shared state
                if network_data:
                    self.shared_state['network_status'] = network_data
                    self.shared_state['attackers'].update(network_data.get('attackers', {}))
                
                # Send to Brain for analysis
                if 'brain' in self.layers and network_data:
                    await self.layers['brain'].analyze_network(network_data)
                
                await asyncio.sleep(self.config.NETWORK_PROCESSING_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in Schrodinger layer: {e}")
                await asyncio.sleep(5)
    
    async def _run_psychographic_layer(self):
        """Run Psychographic Profiler layer task"""
        logger.info("Psychographic Profiler layer task started")
        while self.running:
            try:
                # Get attackers from shared state
                attackers = self.shared_state.get('attackers', {})
                
                # Profile attackers
                for attacker_id, attacker_data in attackers.items():
                    profile = await self.layers['psychographic'].profile_attacker(
                        attacker_id,
                        attacker_data
                    )
                    
                    if profile:
                        self.shared_state['profiles'][attacker_id] = profile
                        
                        # Send to Brain for enhancement
                        if 'brain' in self.layers:
                            enhanced_profile = await self.layers['brain'].enhance_profile(profile)
                            if enhanced_profile:
                                self.shared_state['profiles'][attacker_id] = enhanced_profile
                
                await asyncio.sleep(self.config.PROFILING_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in Psychographic layer: {e}")
                await asyncio.sleep(5)
    
    async def _run_temporal_layer(self):
        """Run Temporal Engine layer task"""
        logger.info("Temporal Engine layer task started")
        while self.running:
            try:
                # Get profiles from shared state
                profiles = self.shared_state.get('profiles', {})
                
                # Process temporal delays for each attacker
                for attacker_id, profile in profiles.items():
                    temporal_status = await self.layers['temporal'].process_attacker(
                        attacker_id,
                        profile
                    )
                    
                    if temporal_status:
                        self.shared_state['temporal_status'][attacker_id] = temporal_status
                        
                        # Generate alerts if needed
                        if temporal_status.get('alert'):
                            self.shared_state['alerts'].append(temporal_status['alert'])
                
                # Update system metrics
                self.shared_state['temporal_status']['system_metrics'] = \
                    self.layers['temporal'].get_system_metrics()
                
                await asyncio.sleep(self.config.TEMPORAL_PROCESSING_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in Temporal layer: {e}")
                await asyncio.sleep(5)
    
    async def _run_predictive_layer(self):
        """Run Predictive Strike layer task"""
        logger.info("Predictive Strike layer task started")
        while self.running:
            try:
                # Get profiles and temporal status
                profiles = self.shared_state.get('profiles', {})
                temporal_status = self.shared_state.get('temporal_status', {})
                
                # Generate predictions for each attacker
                for attacker_id, profile in profiles.items():
                    prediction = await self.layers['predictive'].predict_next_actions(
                        attacker_id,
                        profile,
                        temporal_status.get(attacker_id, {})
                    )
                    
                    if prediction:
                        self.shared_state['predictions'][attacker_id] = prediction
                        
                        # Send to Brain for validation
                        if 'brain' in self.layers:
                            validated = await self.layers['brain'].validate_prediction(prediction)
                            if validated:
                                self.shared_state['predictions'][attacker_id] = validated
                
                await asyncio.sleep(self.config.PREDICTION_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in Predictive layer: {e}")
                await asyncio.sleep(5)
    
    async def _run_ai_vs_ai_layer(self):
        """Run AI vs AI layer task"""
        logger.info("AI vs AI layer task started")
        while self.running:
            try:
                # Get predictions and profiles
                predictions = self.shared_state.get('predictions', {})
                profiles = self.shared_state.get('profiles', {})
                
                # Run AI vs AI battles
                battle_results = await self.layers['ai_vs_ai'].run_battles(
                    predictions,
                    profiles
                )
                
                if battle_results:
                    self.shared_state['ai_battle'] = battle_results
                    
                    # Send to Brain for analysis
                    if 'brain' in self.layers:
                        analysis = await self.layers['brain'].analyze_battle(battle_results)
                        if analysis:
                            self.shared_state['ai_battle']['analysis'] = analysis
                
                await asyncio.sleep(self.config.AI_BATTLE_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in AI vs AI layer: {e}")
                await asyncio.sleep(5)
    
    async def _run_brain_layer(self):
        """Run Phantom Brain layer task"""
        logger.info("Phantom Brain layer task started")
        while self.running:
            try:
                # Generate global threat model
                global_model = await self.layers['brain'].generate_global_threat_model(
                    self.shared_state
                )
                
                if global_model:
                    self.shared_state['system_metrics']['global_threat_model'] = global_model
                    
                    # Generate alerts if threat level is high
                    if global_model.get('global_risk_level') == 'critical':
                        alert = {
                            'level': 'CRITICAL',
                            'message': 'Global threat level critical',
                            'timestamp': datetime.now().isoformat(),
                            'details': global_model
                        }
                        self.shared_state['alerts'].append(alert)
                
                await asyncio.sleep(self.config.BRAIN_ANALYSIS_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in Brain layer: {e}")
                await asyncio.sleep(5)
    
    async def handle_layer_failure(self, layer_name: str, error: Exception):
        """Handle layer failure gracefully"""
        logger.error(f"Layer {layer_name} failed: {error}")
        
        # Log failure to structured JSON
        failure_log = {
            'timestamp': datetime.now().isoformat(),
            'layer': layer_name,
            'error': str(error),
            'error_type': type(error).__name__
        }
        
        # Attempt to restart the layer
        try:
            logger.info(f"Attempting to restart layer {layer_name}")
            if layer_name in self.layers:
                await self.layers[layer_name].stop()
                await asyncio.sleep(2)
                await self.layers[layer_name].start()
                
                # Restart the task
                if layer_name in self.layer_tasks:
                    self.layer_tasks[layer_name].cancel()
                    try:
                        await self.layer_tasks[layer_name]
                    except asyncio.CancelledError:
                        pass
                    
                    # Recreate task based on layer
                    if layer_name == 'schrodinger':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_schrodinger_layer())
                    elif layer_name == 'psychographic':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_psychographic_layer())
                    elif layer_name == 'temporal':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_temporal_layer())
                    elif layer_name == 'predictive':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_predictive_layer())
                    elif layer_name == 'ai_vs_ai':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_ai_vs_ai_layer())
                    elif layer_name == 'brain':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_brain_layer())
                    # v3.0: Restart new layers
                    elif layer_name == 'multi_model_brain':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_multi_model_brain_layer())
                    elif layer_name == 'deep_detection':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_deep_detection_layer())
                    elif layer_name == 'advanced_deception':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_advanced_deception_layer())
                    elif layer_name == 'honeytoken_manager':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_honeytoken_manager_layer())
                    # v4.0: Restart new layers
                    elif layer_name == 'mitre_mapper':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_mitre_mapper_layer())
                    elif layer_name == 'siem_integration':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_siem_integration_layer())
                    elif layer_name == 'tenant_manager':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_tenant_manager_layer())
                    elif layer_name == 'report_generator':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_report_generator_layer())
                    # v5.0: Restart new layers
                    elif layer_name == 'threat_intel':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_threat_intel_layer())
                    elif layer_name == 'autonomous_defense':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_autonomous_defense_layer())
                    elif layer_name == 'ai_assistant':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_ai_assistant_layer())
                    elif layer_name == 'compliance_engine':
                        self.layer_tasks[layer_name] = asyncio.create_task(self._run_compliance_engine_layer())
                
                logger.info(f"Layer {layer_name} restarted successfully")
                
        except Exception as restart_error:
            logger.error(f"Failed to restart layer {layer_name}: {restart_error}")
            # Continue running without this layer
    
    # v3.0: Multi-Model Brain layer task
    async def _run_multi_model_brain_layer(self):
        """Run Multi-Model Brain layer task (3-stage AI decision chain)"""
        logger.info("Multi-Model Brain layer task started")
        while self.running:
            try:
                # Get events from shared state
                attackers = self.shared_state.get('attackers', {})
                
                # Run full decision chain for each attacker
                for attacker_id, attacker_data in attackers.items():
                    events = attacker_data.get('events', [])
                    if events:
                        execution_plan = await self.layers['multi_model_brain'].full_chain(events)
                        self.shared_state['decision_chain'] = execution_plan.model_dump()
                
                await asyncio.sleep(2)  # Process every 2 seconds
                
            except Exception as e:
                logger.error(f"Error in Multi-Model Brain layer: {e}")
                await asyncio.sleep(5)
    
    # v3.0: Deep Detection layer task
    async def _run_deep_detection_layer(self):
        """Run Deep Detection layer task (sub-100ms detection)"""
        logger.info("Deep Detection layer task started")
        while self.running:
            try:
                # Get attackers from shared state
                attackers = self.shared_state.get('attackers', {})
                
                # Analyze each attacker with deep detection
                for attacker_id, attacker_data in attackers.items():
                    events = attacker_data.get('events', [])
                    if events:
                        detection_result = await self.layers['deep_detection'].analyze_attacker(attacker_id, events)
                        self.shared_state['deep_detection'][attacker_id] = detection_result
                
                await asyncio.sleep(0.5)  # Process every 500ms
                
            except Exception as e:
                logger.error(f"Error in Deep Detection layer: {e}")
                await asyncio.sleep(5)
    
    # v3.0: Advanced Deception layer task
    async def _run_advanced_deception_layer(self):
        """Run Advanced Deception layer task (fake OS/network/data)"""
        logger.info("Advanced Deception layer task started")
        while self.running:
            try:
                # Get attackers from shared state
                attackers = self.shared_state.get('attackers', {})
                
                # Generate deception for each attacker
                for attacker_id, attacker_data in attackers.items():
                    # Generate consistent network topology
                    network_map = self.layers['advanced_deception'].generate_fake_network_topology(attacker_id)
                    
                    # Store in shared state
                    if 'deception' not in self.shared_state:
                        self.shared_state['deception'] = {}
                    self.shared_state['deception'][attacker_id] = network_map.model_dump()
                
                await asyncio.sleep(10)  # Process every 10 seconds
                
            except Exception as e:
                logger.error(f"Error in Advanced Deception layer: {e}")
                await asyncio.sleep(5)
    
    # v3.0: Honeytoken Manager layer task
    async def _run_honeytoken_manager_layer(self):
        """Run Honeytoken Manager layer task (track all honeytokens)"""
        logger.info("Honeytoken Manager layer task started")
        while self.running:
            try:
                # Cleanup expired honeytokens
                self.layers['honeytoken_manager'].cleanup_expired()
                
                # Update system metrics
                metrics = await self.layers['honeytoken_manager'].get_system_metrics()
                self.shared_state['honeytoken_metrics'] = metrics
                
                await asyncio.sleep(60)  # Process every minute
                
            except Exception as e:
                logger.error(f"Error in Honeytoken Manager layer: {e}")
                await asyncio.sleep(5)
    
    # v4.0: MITRE Mapper layer task
    async def _run_mitre_mapper_layer(self):
        """Run MITRE ATT&CK Mapper layer task"""
        logger.info("MITRE Mapper layer task started")
        while self.running:
            try:
                # Process attacker actions and map to MITRE
                attackers = self.shared_state.get('attackers', {})
                for attacker_id, attacker_data in attackers.items():
                    events = attacker_data.get('events', [])
                    for event in events:
                        # Map to MITRE technique
                        pass  # Would process actual events
                
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Error in MITRE Mapper layer: {e}")
                await asyncio.sleep(5)
    
    # v4.0: SIEM Integration layer task
    async def _run_siem_integration_layer(self):
        """Run SIEM Integration layer task (flush batches)"""
        logger.info("SIEM Integration layer task started")
        while self.running:
            try:
                # Flush SIEM batches periodically
                await self.layers['siem_integration']._flush_batches()
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Error in SIEM Integration layer: {e}")
                await asyncio.sleep(5)
    
    # v4.0: Tenant Manager layer task
    async def _run_tenant_manager_layer(self):
        """Run Tenant Manager layer task"""
        logger.info("Tenant Manager layer task started")
        while self.running:
            try:
                # Update tenant stats
                metrics = await self.layers['tenant_manager'].get_system_metrics()
                self.shared_state['tenant_metrics'] = metrics
                await asyncio.sleep(300)  # Process every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in Tenant Manager layer: {e}")
                await asyncio.sleep(5)
    
    # v4.0: Report Generator layer task
    async def _run_report_generator_layer(self):
        """Run Report Generator layer task"""
        logger.info("Report Generator layer task started")
        while self.running:
            try:
                # Update report generator metrics
                metrics = await self.layers['report_generator'].get_system_metrics()
                self.shared_state['report_metrics'] = metrics
                await asyncio.sleep(300)  # Process every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in Report Generator layer: {e}")
                await asyncio.sleep(5)
    
    # v5.0: Threat Intelligence layer task
    async def _run_threat_intel_layer(self):
        """Run Threat Intelligence Engine layer task"""
        logger.info("Threat Intelligence Engine layer task started")
        while self.running:
            try:
                # Update threat intel metrics
                metrics = await self.layers['threat_intel'].get_system_metrics()
                self.shared_state['threat_intel_metrics'] = metrics
                await asyncio.sleep(3600)  # Process every hour
                
            except Exception as e:
                logger.error(f"Error in Threat Intelligence layer: {e}")
                await asyncio.sleep(5)
    
    # v5.0: Autonomous Defense layer task
    async def _run_autonomous_defense_layer(self):
        """Run Autonomous Defense Engine layer task"""
        logger.info("Autonomous Defense Engine layer task started")
        while self.running:
            try:
                # Update defense metrics
                metrics = await self.layers['autonomous_defense'].get_system_metrics()
                self.shared_state['autonomous_defense_metrics'] = metrics
                await asyncio.sleep(60)  # Process every minute
                
            except Exception as e:
                logger.error(f"Error in Autonomous Defense layer: {e}")
                await asyncio.sleep(5)
    
    # v5.0: AI Assistant layer task
    async def _run_ai_assistant_layer(self):
        """Run AI Assistant Engine layer task"""
        logger.info("AI Assistant Engine layer task started")
        while self.running:
            try:
                # Update assistant metrics
                metrics = await self.layers['ai_assistant'].get_system_metrics()
                self.shared_state['ai_assistant_metrics'] = metrics
                await asyncio.sleep(300)  # Process every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in AI Assistant layer: {e}")
                await asyncio.sleep(5)
    
    # v5.0: Compliance Engine layer task
    async def _run_compliance_engine_layer(self):
        """Run Compliance Engine layer task"""
        logger.info("Compliance Engine layer task started")
        while self.running:
            try:
                # Update compliance metrics
                metrics = await self.layers['compliance_engine'].get_system_metrics()
                self.shared_state['compliance_metrics'] = metrics
                await asyncio.sleep(300)  # Process every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in Compliance Engine layer: {e}")
                await asyncio.sleep(5)
    
    async def start(self):
        """Start the orchestrator and all layers"""
        logger.info("Starting PHANTOM MIND Orchestrator")
        self.running = True
        
        # Initialize layers
        if not await self.initialize():
            logger.error("Failed to initialize layers")
            return False
        
        # Start layer tasks
        await self.start_layer_tasks()
        
        logger.info("PHANTOM MIND Orchestrator started successfully")
        return True
    
    async def stop(self):
        """Stop the orchestrator and all layers"""
        logger.info("Stopping PHANTOM MIND Orchestrator")
        self.running = False
        
        # Cancel all layer tasks
        for task_name, task in self.layer_tasks.items():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        # Stop all layers
        for layer_name, layer in self.layers.items():
            try:
                await layer.stop()
            except Exception as e:
                logger.error(f"Error stopping layer {layer_name}: {e}")
        
        logger.info("PHANTOM MIND Orchestrator stopped")
    
    def get_shared_state(self) -> Dict[str, Any]:
        """Get current shared state"""
        return self.shared_state
    
    def get_layer_status(self) -> Dict[str, bool]:
        """Get status of all layers"""
        return {
            layer_name: layer_name in self.layers and self.layer_tasks.get(layer_name, None) is not None
            for layer_name in [
                'schrodinger', 'psychographic', 'temporal', 'predictive', 'ai_vs_ai', 'brain',
                'multi_model_brain', 'deep_detection', 'advanced_deception', 'honeytoken_manager',
                'mitre_mapper', 'siem_integration', 'tenant_manager', 'report_generator',
                'threat_intel', 'autonomous_defense', 'ai_assistant', 'compliance_engine'
            ]
        }


@asynccontextmanager
async def orchestrator_context(config: Config):
    """Context manager for orchestrator lifecycle"""
    orchestrator = PhantomOrchestrator(config)
    try:
        await orchestrator.start()
        yield orchestrator
    finally:
        await orchestrator.stop()


async def main():
    """Main entry point"""
    config = Config()
    orchestrator = PhantomOrchestrator(config)
    
    try:
        await orchestrator.start()
        
        # Keep running until interrupted
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    finally:
        await orchestrator.stop()


if __name__ == "__main__":
    asyncio.run(main())
