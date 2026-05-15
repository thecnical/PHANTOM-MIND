"""
PHANTOM MIND v3.0 - Multi-Model Brain Engine
3-stage AI decision chain for red team operations
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from loguru import logger

from config import Config


class TriageReport(BaseModel):
    """Stage 1 output: Classified attacker events"""
    attacker_id: str = Field(description="Unique attacker identifier")
    severity: str = Field(description="Severity level: LOW/MEDIUM/HIGH/CRITICAL")
    event_type: str = Field(description="Type of attack event")
    confidence: float = Field(description="Classification confidence 0.0-1.0")
    raw_events: List[Dict[str, Any]] = Field(description="Original raw events")
    timestamp: str = Field(description="Triage timestamp")


class StrategyDecision(BaseModel):
    """Stage 2 output: Counter-strategy selection"""
    strategy_id: str = Field(description="Strategy identifier")
    strategy_name: str = Field(description="Human-readable strategy name")
    description: str = Field(description="Strategy description")
    confidence: float = Field(description="Strategy confidence 0.0-1.0")
    playbook_actions: List[str] = Field(description="Actions from playbook")
    risk_assessment: str = Field(description="Risk assessment")
    timestamp: str = Field(description="Strategy timestamp")


class ExecutionPlan(BaseModel):
    """Stage 3 output: Per-layer execution instructions"""
    execution_id: str = Field(description="Unique execution identifier")
    triage_report: TriageReport = Field(description="Stage 1 result")
    strategy_decision: StrategyDecision = Field(description="Stage 2 result")
    layer_instructions: Dict[str, Dict[str, Any]] = Field(
        description="Instructions for each engine layer"
    )
    expected_outcomes: List[str] = Field(description="Expected outcomes")
    timestamp: str = Field(description="Execution timestamp")


class MultiModelBrain:
    """
    3-stage AI decision chain for PHANTOM MIND v3.0
    Uses Claude AI for each stage with Redis caching
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.claude_client = None
        self.redis = None
        self.system_metrics = {
            'triage_calls': 0,
            'strategy_calls': 0,
            'execution_calls': 0,
            'full_chain_calls': 0,
            'cache_hits': 0,
            'total_latency_ms': 0
        }
        
    async def start(self):
        """Initialize the multi-model brain"""
        logger.info("Starting Multi-Model Brain v3.0")
        
        # Initialize Claude client
        try:
            import anthropic
            self.claude_client = anthropic.Anthropic(
                api_key=self.config.CLAUDE_API_KEY
            )
            logger.info("Claude client initialized")
        except Exception as e:
            logger.warning(f"Claude client initialization failed: {e}")
            logger.warning("Multi-Model Brain will use fallback logic")
        
        # Initialize Redis
        try:
            import aioredis
            self.redis = await aioredis.from_url(self.config.REDIS_URL)
            logger.info("Redis client initialized for Multi-Model Brain")
        except Exception as e:
            logger.warning(f"Redis initialization failed: {e}")
        
        self.running = True
        logger.info("Multi-Model Brain v3.0 started")
    
    async def stop(self):
        """Stop the multi-model brain"""
        logger.info("Stopping Multi-Model Brain")
        self.running = False
        
        if self.redis:
            await self.redis.close()
        
        logger.info("Multi-Model Brain stopped")
    
    async def _call_claude(self, prompt: str, system_prompt: str = None) -> str:
        """
        Call Claude API with fallback to mock response
        """
        if self.claude_client:
            try:
                message = self.claude_client.messages.create(
                    model="claude-opus-4-20250514",
                    max_tokens=1000,
                    system=system_prompt or "You are a cybersecurity expert analyzing attack patterns.",
                    messages=[{"role": "user", "content": prompt}]
                )
                return message.content[0].text
            except Exception as e:
                logger.warning(f"Claude API call failed: {e}")
        
        # Fallback mock response
        return self._generate_fallback_response(prompt)
    
    def _generate_fallback_response(self, prompt: str) -> str:
        """Generate fallback response when Claude is unavailable"""
        return json.dumps({
            "fallback": True,
            "reasoning": "Claude API unavailable, using rule-based fallback",
            "confidence": 0.5
        })
    
    async def _cache_get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.redis:
            return None
        
        try:
            cached = await self.redis.get(key)
            if cached:
                self.system_metrics['cache_hits'] += 1
                return json.loads(cached)
        except Exception as e:
            logger.warning(f"Cache get failed: {e}")
        
        return None
    
    async def _cache_set(self, key: str, value: Any, ttl: int = 3600):
        """Set value in cache with TTL"""
        if not self.redis:
            return
        
        try:
            await self.redis.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.warning(f"Cache set failed: {e}")
    
    async def run_triage(self, events: List[Dict[str, Any]]) -> TriageReport:
        """
        STAGE 1 - TRIAGE AI
        Classify severity, assign attacker_id, deduplicate events
        """
        start_time = datetime.now()
        self.system_metrics['triage_calls'] += 1
        
        # Check cache
        cache_key = f"triage:{hash(str(events))}"
        cached = await self._cache_get(cache_key)
        if cached:
            return TriageReport(**cached)
        
        # Build prompt for Claude
        prompt = f"""
        Analyze these attacker events and provide a triage report:
        
        Events: {json.dumps(events, indent=2)}
        
        Provide JSON response with:
        - severity: LOW/MEDIUM/HIGH/CRITICAL
        - event_type: classification of attack type
        - confidence: 0.0-1.0 confidence score
        - reasoning: brief explanation
        """
        
        try:
            response = await self._call_claude(prompt)
            result = json.loads(response)
            
            triage_report = TriageReport(
                attacker_id=events[0].get('attacker_id', str(uuid.uuid4())),
                severity=result.get('severity', 'MEDIUM'),
                event_type=result.get('event_type', 'UNKNOWN'),
                confidence=result.get('confidence', 0.5),
                raw_events=events,
                timestamp=datetime.now().isoformat()
            )
            
            # Cache result
            await self._cache_set(cache_key, triage_report.model_dump(), ttl=3600)
            
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            self.system_metrics['total_latency_ms'] += latency_ms
            
            return triage_report
            
        except Exception as e:
            logger.error(f"Triage failed: {e}")
            # Fallback triage
            return TriageReport(
                attacker_id=events[0].get('attacker_id', str(uuid.uuid4())),
                severity='MEDIUM',
                event_type='UNKNOWN',
                confidence=0.3,
                raw_events=events,
                timestamp=datetime.now().isoformat()
            )
    
    async def run_strategy(self, triage: TriageReport) -> StrategyDecision:
        """
        STAGE 2 - STRATEGY AI
        Select best counter-strategy from playbook
        """
        start_time = datetime.now()
        self.system_metrics['strategy_calls'] += 1
        
        # Check cache
        cache_key = f"strategy:{triage.attacker_id}:{triage.severity}"
        cached = await self._cache_get(cache_key)
        if cached:
            return StrategyDecision(**cached)
        
        # Build prompt for Claude
        prompt = f"""
        Based on this triage report, select the best counter-strategy:
        
        Triage Report: {triage.model_dump_json(indent=2)}
        
        Available strategies:
        1. DELAY - Temporal delay engine
        2. DECEIVE - Advanced deception engine
        3. DETECT - Deep detection engine
        4. IGNORE - Low priority, monitor only
        5. ESCALATE - High priority, immediate response
        
        Provide JSON response with:
        - strategy_id: one of the above
        - strategy_name: human-readable name
        - description: why this strategy
        - confidence: 0.0-1.0 confidence
        - playbook_actions: list of specific actions
        - risk_assessment: risk level
        """
        
        try:
            response = await self._call_claude(prompt)
            result = json.loads(response)
            
            strategy_decision = StrategyDecision(
                strategy_id=result.get('strategy_id', 'DELAY'),
                strategy_name=result.get('strategy_name', 'Delay Strategy'),
                description=result.get('description', 'Temporal delay'),
                confidence=result.get('confidence', 0.7),
                playbook_actions=result.get('playbook_actions', ['apply_temporal_delay']),
                risk_assessment=result.get('risk_assessment', 'LOW'),
                timestamp=datetime.now().isoformat()
            )
            
            # Cache result
            await self._cache_set(cache_key, strategy_decision.model_dump(), ttl=3600)
            
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            self.system_metrics['total_latency_ms'] += latency_ms
            
            return strategy_decision
            
        except Exception as e:
            logger.error(f"Strategy selection failed: {e}")
            # Fallback strategy
            return StrategyDecision(
                strategy_id='DELAY',
                strategy_name='Delay Strategy',
                description='Apply temporal delay',
                confidence=0.5,
                playbook_actions=['apply_temporal_delay'],
                risk_assessment='LOW',
                timestamp=datetime.now().isoformat()
            )
    
    async def run_execution(self, strategy: StrategyDecision) -> ExecutionPlan:
        """
        STAGE 3 - EXECUTION AI
        Generate exact actions for each engine layer
        """
        start_time = datetime.now()
        self.system_metrics['execution_calls'] += 1
        
        # Check cache
        cache_key = f"execution:{strategy.strategy_id}:{strategy.strategy_name}"
        cached = await self._cache_get(cache_key)
        if cached:
            return ExecutionPlan(**cached)
        
        # Build prompt for Claude
        prompt = f"""
        Generate execution plan for this strategy:
        
        Strategy Decision: {strategy.model_dump_json(indent=2)}
        
        Available engine layers:
        - schrodinger: Network deception
        - psychographic: Attacker profiling
        - temporal: Delay engine
        - predictive: Prediction engine
        - ai_vs_ai: AI battle engine
        - deep_detection: Packet analysis
        - advanced_deception: Fake data generation
        
        Provide JSON response with:
        - layer_instructions: dict with instructions for each relevant layer
        - expected_outcomes: list of expected results
        """
        
        try:
            response = await self._call_claude(prompt)
            result = json.loads(response)
            
            execution_plan = ExecutionPlan(
                execution_id=str(uuid.uuid4()),
                triage_report=TriageReport(
                    attacker_id="pending",
                    severity="MEDIUM",
                    event_type="UNKNOWN",
                    confidence=0.0,
                    raw_events=[],
                    timestamp=datetime.now().isoformat()
                ),
                strategy_decision=strategy,
                layer_instructions=result.get('layer_instructions', {}),
                expected_outcomes=result.get('expected_outcomes', ['delay_attacker']),
                timestamp=datetime.now().isoformat()
            )
            
            # Cache result
            await self._cache_set(cache_key, execution_plan.model_dump(), ttl=3600)
            
            latency_ms = (datetime.now() - start_time).total_seconds() * 1000
            self.system_metrics['total_latency_ms'] += latency_ms
            
            return execution_plan
            
        except Exception as e:
            logger.error(f"Execution planning failed: {e}")
            # Fallback execution plan
            return ExecutionPlan(
                execution_id=str(uuid.uuid4()),
                triage_report=TriageReport(
                    attacker_id="pending",
                    severity="MEDIUM",
                    event_type="UNKNOWN",
                    confidence=0.0,
                    raw_events=[],
                    timestamp=datetime.now().isoformat()
                ),
                strategy_decision=strategy,
                layer_instructions={
                    'temporal': {'action': 'apply_delay', 'duration': 480}
                },
                expected_outcomes=['delay_attacker'],
                timestamp=datetime.now().isoformat()
            )
    
    async def full_chain(self, events: List[Dict[str, Any]]) -> ExecutionPlan:
        """
        Run complete 3-stage decision chain
        Target: < 2 seconds total latency
        """
        start_time = datetime.now()
        self.system_metrics['full_chain_calls'] += 1
        
        logger.info(f"Starting full decision chain for {len(events)} events")
        
        # Stage 1: Triage
        triage = await self.run_triage(events)
        logger.info(f"Stage 1 (Triage) completed: {triage.severity}")
        
        # Stage 2: Strategy
        strategy = await self.run_strategy(triage)
        logger.info(f"Stage 2 (Strategy) completed: {strategy.strategy_name}")
        
        # Stage 3: Execution
        execution = await self.run_execution(strategy)
        execution.triage_report = triage  # Link back to triage
        logger.info(f"Stage 3 (Execution) completed: {execution.execution_id}")
        
        total_latency = (datetime.now() - start_time).total_seconds()
        logger.info(f"Full chain completed in {total_latency:.2f} seconds")
        
        if total_latency > 2.0:
            logger.warning(f"Chain latency exceeded 2 second target: {total_latency:.2f}s")
        
        return execution
    
    async def explain_decision(self, plan: ExecutionPlan) -> str:
        """
        Generate human-readable explanation of the decision chain
        """
        explanation = f"""
PHANTOM MIND v3.0 Decision Chain Explanation
═════════════════════════════════════════════

STAGE 1 - TRIAGE:
  Attacker ID: {plan.triage_report.attacker_id}
  Severity: {plan.triage_report.severity}
  Event Type: {plan.triage_report.event_type}
  Confidence: {plan.triage_report.confidence:.2f}

STAGE 2 - STRATEGY:
  Selected Strategy: {plan.strategy_decision.strategy_name}
  Confidence: {plan.strategy_decision.confidence:.2f}
  Risk Assessment: {plan.strategy_decision.risk_assessment}
  Actions: {', '.join(plan.strategy_decision.playbook_actions)}

STAGE 3 - EXECUTION:
  Execution ID: {plan.execution_id}
  Layers Involved: {', '.join(plan.layer_instructions.keys())}
  Expected Outcomes: {', '.join(plan.expected_outcomes)}

Generated: {plan.timestamp}
"""
        return explanation
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        avg_latency = 0
        if self.system_metrics['full_chain_calls'] > 0:
            avg_latency = self.system_metrics['total_latency_ms'] / self.system_metrics['full_chain_calls']
        
        return {
            **self.system_metrics,
            'average_chain_latency_ms': avg_latency,
            'cache_hit_rate': self.system_metrics['cache_hits'] / max(1, self.system_metrics['triage_calls'] + self.system_metrics['strategy_calls'] + self.system_metrics['execution_calls'])
        }
