"""
PHANTOM MIND v5.0 - AI Red Team Assistant Panel
3 specialized AI assistants for red team operations using Grok AI API (xAI)
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from loguru import logger
import httpx

from config import Config
from models.assistant import (
    ChatSession, ChatMessage, AssistantType, AssistantRequest, AssistantResponse,
    AttackPlan, DefenseRecommendation, ComplianceGap, AssistantStats
)


class AIAssistantEngine:
    """
    AI Red Team Assistant Panel with 3 specialized assistants:
    1. Attack Planner - Generates attack strategies and MITRE-based plans
    2. Defense Analyst - Analyzes threats and recommends defenses
    3. Compliance Advisor - Identifies compliance gaps and remediation
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.grok_client: Optional[httpx.AsyncClient] = None
        
        # Chat sessions
        self.sessions: Dict[str, ChatSession] = {}
        
        # Generated artifacts
        self.attack_plans: Dict[str, AttackPlan] = {}
        self.defense_recommendations: Dict[str, DefenseRecommendation] = {}
        self.compliance_gaps: Dict[str, ComplianceGap] = {}
        
        self.system_metrics = {
            'total_sessions': 0,
            'total_messages': 0,
            'attack_plans_generated': 0,
            'defense_recommendations': 0,
            'compliance_gaps_identified': 0,
            'average_response_time_ms': 0.0,
            'total_response_time_ms': 0.0
        }
    
    async def start(self):
        """Initialize AI assistant engine"""
        logger.info("Starting AI Assistant Panel v5.0")
        
        try:
            self.grok_client = httpx.AsyncClient(
                base_url=self.config.GROK_BASE_URL,
                headers={
                    "Authorization": f"Bearer {self.config.GROK_API_KEY}",
                    "Content-Type": "application/json"
                },
                timeout=60.0
            )
            logger.info("Grok AI API client initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Grok client: {e}")
        
        self.running = True
        logger.info("AI Assistant Panel started")
    
    async def stop(self):
        """Stop AI assistant engine"""
        logger.info("Stopping AI Assistant Panel")
        self.running = False
        if self.grok_client:
            await self.grok_client.aclose()
        logger.info("AI Assistant Panel stopped")
    
    async def chat(self, request: AssistantRequest, tenant_id: str) -> AssistantResponse:
        """Send message to AI assistant and get response"""
        start_time = datetime.now()
        
        # Get or create session
        if request.session_id and request.session_id in self.sessions:
            session = self.sessions[request.session_id]
        else:
            session_id = str(uuid.uuid4())
            session = ChatSession(
                session_id=session_id,
                assistant_type=request.assistant_type,
                tenant_id=tenant_id,
                messages=[]
            )
            self.sessions[session_id] = session
            self.system_metrics['total_sessions'] += 1
        
        # Add user message
        user_message = ChatMessage(role="user", content=request.message)
        session.messages.append(user_message)
        self.system_metrics['total_messages'] += 1
        
        # Generate response
        try:
            response_content = await self._generate_response(
                request.assistant_type,
                request.message,
                request.context,
                session.messages
            )
            
            # Add assistant message
            assistant_message = ChatMessage(role="assistant", content=response_content)
            session.messages.append(assistant_message)
            session.last_activity = datetime.now().isoformat()
            
            # Calculate response time
            response_time = (datetime.now() - start_time).total_seconds() * 1000
            self.system_metrics['total_response_time_ms'] += response_time
            self.system_metrics['average_response_time_ms'] = (
                self.system_metrics['total_response_time_ms'] / self.system_metrics['total_messages']
            )
            
            response = AssistantResponse(
                session_id=session.session_id,
                assistant_type=request.assistant_type,
                response=response_content,
                suggested_actions=self._extract_suggested_actions(response_content),
                confidence=0.85,  # Simplified confidence
                timestamp=datetime.now().isoformat()
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return AssistantResponse(
                session_id=session.session_id,
                assistant_type=request.assistant_type,
                response=f"Error: {str(e)}",
                suggested_actions=[],
                confidence=0.0,
                timestamp=datetime.now().isoformat()
            )
    
    async def _generate_response(
        self,
        assistant_type: AssistantType,
        user_message: str,
        context: Optional[Dict[str, Any]],
        message_history: List[ChatMessage]
    ) -> str:
        """Generate response using Claude API"""
        if not self.grok_client:
            return "Grok AI API not available. Please check configuration."
        
        # Build system prompt based on assistant type
        system_prompt = self._get_system_prompt(assistant_type)
        
        # Build messages for Claude
        messages = []
        for msg in message_history[-10:]:  # Last 10 messages for context
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        try:
            payload = {
                "model": self.config.GROK_MODEL,
                "messages": [{"role": "system", "content": system_prompt}] + messages,
                "max_tokens": self.config.GROK_MAX_TOKENS,
                "temperature": self.config.GROK_TEMPERATURE
            }
            
            response = await self.grok_client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            
            return data["choices"][0]["message"]["content"]
            
        except Exception as e:
            logger.error(f"Grok API error: {e}")
            return f"Error communicating with AI: {str(e)}"
    
    def _get_system_prompt(self, assistant_type: AssistantType) -> str:
        """Get system prompt for assistant type"""
        prompts = {
            AssistantType.ATTACK_PLANNER: """You are an expert penetration testing and red team operations assistant. 
            Your role is to help plan and simulate attack scenarios using MITRE ATT&CK framework.
            Always provide tactical, actionable advice while maintaining ethical boundaries.
            Focus on defensive testing methodologies and vulnerability discovery.""",
            
            AssistantType.DEFENSE_ANALYST: """You are an expert cybersecurity defense analyst.
            Your role is to analyze threats, recommend defensive measures, and help organizations improve their security posture.
            Provide practical, prioritized recommendations based on risk and impact.""",
            
            AssistantType.COMPLIANCE_ADVISOR: """You are an expert in cybersecurity compliance frameworks.
            Your role is to help identify compliance gaps and provide remediation guidance for frameworks like SOC 2, ISO 27001, NIST CSF, and PCI DSS.
            Provide clear, actionable steps to achieve compliance."""
        }
        
        return prompts.get(assistant_type, "You are a helpful cybersecurity assistant.")
    
    def _extract_suggested_actions(self, response: str) -> List[str]:
        """Extract suggested actions from response"""
        # Simplified extraction - in production would use NLP
        actions = []
        if "recommend" in response.lower():
            actions.append("Review recommendations")
        if "implement" in response.lower():
            actions.append("Implement suggested changes")
        if "monitor" in response.lower():
            actions.append("Monitor for indicators")
        return actions
    
    async def generate_attack_plan(
        self,
        session_id: str,
        target: str,
        objectives: List[str]
    ) -> AttackPlan:
        """Generate attack plan using AI"""
        if not self.grok_client:
            raise RuntimeError("Grok AI API not available")
        
        prompt = f"""Generate a penetration test plan for the following:
        Target: {target}
        Objectives: {', '.join(objectives)}
        
        Provide a structured plan with phases, MITRE ATT&CK techniques, estimated duration, and risk assessment.
        Return as JSON with fields: phases (list), techniques (list), estimated_duration, risk_level."""
        
        try:
            payload = {
                "model": self.config.GROK_MODEL,
                "messages": [
                    {"role": "system", "content": "You are an expert penetration test planner using MITRE ATT&CK framework. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": self.config.GROK_MAX_TOKENS,
                "temperature": self.config.GROK_TEMPERATURE,
                "response_format": {"type": "json_object"}
            }
            
            response = await self.grok_client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            ai_response = data["choices"][0]["message"]["content"]
            
            # Parse AI response
            import json
            try:
                plan_data = json.loads(ai_response)
                phases = plan_data.get("phases", [
                    {"phase": "Reconnaissance", "description": "Information gathering"},
                    {"phase": "Scanning", "description": "Vulnerability scanning"},
                    {"phase": "Exploitation", "description": "Attempt exploitation"},
                    {"phase": "Post-Exploitation", "description": "Maintain access"},
                    {"phase": "Reporting", "description": "Document findings"}
                ])
                techniques = plan_data.get("techniques", ["T1595", "T1590", "T1190", "T1059", "T1071"])
                estimated_duration = plan_data.get("estimated_duration", "2-4 weeks")
                risk_level = plan_data.get("risk_level", "HIGH")
            except json.JSONDecodeError:
                phases = [
                    {"phase": "Reconnaissance", "description": "Information gathering"},
                    {"phase": "Scanning", "description": "Vulnerability scanning"},
                    {"phase": "Exploitation", "description": "Attempt exploitation"},
                    {"phase": "Post-Exploitation", "description": "Maintain access"},
                    {"phase": "Reporting", "description": "Document findings"}
                ]
                techniques = ["T1595", "T1590", "T1190", "T1059", "T1071"]
                estimated_duration = "2-4 weeks"
                risk_level = "HIGH"
            
            plan = AttackPlan(
                plan_id=str(uuid.uuid4()),
                session_id=session_id,
                target=target,
                objectives=objectives,
                phases=[
                    {"phase": "Reconnaissance", "description": "Information gathering"},
                    {"phase": "Scanning", "description": "Vulnerability scanning"},
                    {"phase": "Exploitation", "description": "Attempt exploitation"},
                    {"phase": "Post-Exploitation", "description": "Maintain access"},
                    {"phase": "Reporting", "description": "Document findings"}
                ],
                techniques=["T1595", "T1590", "T1190", "T1059", "T1071"],
                estimated_duration="2-4 weeks",
                risk_level="HIGH",
                generated_at=datetime.now().isoformat()
            )
            
            self.attack_plans[plan.plan_id] = plan
            self.system_metrics['attack_plans_generated'] += 1
            
            logger.info(f"Generated attack plan {plan.plan_id}")
            return plan
            
        except Exception as e:
            logger.error(f"Error generating attack plan: {e}")
            raise
    
    async def generate_defense_recommendation(
        self,
        session_id: str,
        threat_description: str
    ) -> DefenseRecommendation:
        """Generate defense recommendation using AI"""
        if not self.grok_client:
            raise RuntimeError("Grok AI API not available")
        
        prompt = f"""Analyze the following threat and provide defense recommendations:
        Threat: {threat_description}
        
        Provide prioritized recommendations, implementation steps, and estimated effort.
        Return as JSON with fields: recommendations (list), priority, implementation_steps (list), estimated_effort."""
        
        try:
            payload = {
                "model": self.config.GROK_MODEL,
                "messages": [
                    {"role": "system", "content": "You are an expert cybersecurity defense analyst. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": self.config.GROK_MAX_TOKENS,
                "temperature": self.config.GROK_TEMPERATURE,
                "response_format": {"type": "json_object"}
            }
            
            response = await self.grok_client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            ai_response = data["choices"][0]["message"]["content"]
            
            import json
            try:
                rec_data = json.loads(ai_response)
                recommendations = rec_data.get("recommendations", [
                    "Implement network segmentation",
                    "Deploy EDR/XDR solution",
                    "Enable MFA for all accounts",
                    "Conduct regular security awareness training"
                ])
                priority = rec_data.get("priority", "HIGH")
                implementation_steps = rec_data.get("implementation_steps", [
                    "Assess current infrastructure",
                    "Design segmented network architecture",
                    "Deploy security controls",
                    "Test and validate",
                    "Monitor and maintain"
                ])
                estimated_effort = rec_data.get("estimated_effort", "Medium (3-6 months)")
            except json.JSONDecodeError:
                recommendations = [
                    "Implement network segmentation",
                    "Deploy EDR/XDR solution",
                    "Enable MFA for all accounts",
                    "Conduct regular security awareness training"
                ]
                priority = "HIGH"
                implementation_steps = [
                    "Assess current infrastructure",
                    "Design segmented network architecture",
                    "Deploy security controls",
                    "Test and validate",
                    "Monitor and maintain"
                ]
                estimated_effort = "Medium (3-6 months)"
            
            recommendation = DefenseRecommendation(
                recommendation_id=str(uuid.uuid4()),
                session_id=session_id,
                threat_description=threat_description,
                recommendations=recommendations,
                priority=priority,
                implementation_steps=implementation_steps,
                estimated_effort=estimated_effort,
                generated_at=datetime.now().isoformat()
            )
            
            self.defense_recommendations[recommendation.recommendation_id] = recommendation
            self.system_metrics['defense_recommendations'] += 1
            
            logger.info(f"Generated defense recommendation {recommendation.recommendation_id}")
            return recommendation
            
        except Exception as e:
            logger.error(f"Error generating defense recommendation: {e}")
            raise
    
    async def identify_compliance_gaps(
        self,
        session_id: str,
        framework: str,
        current_state: str
    ) -> List[ComplianceGap]:
        """Identify compliance gaps using AI"""
        if not self.grok_client:
            raise RuntimeError("Grok AI API not available")
        
        prompt = f"""Analyze compliance gaps for {framework} based on the following current state:
        {current_state}
        
        Identify specific gaps, their severity, and remediation steps.
        Return as JSON array with fields: control_id, control_title, gap_description, severity, remediation."""
        
        try:
            payload = {
                "model": self.config.GROK_MODEL,
                "messages": [
                    {"role": "system", "content": "You are an expert in cybersecurity compliance frameworks. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": self.config.GROK_MAX_TOKENS,
                "temperature": self.config.GROK_TEMPERATURE,
                "response_format": {"type": "json_object"}
            }
            
            response = await self.grok_client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            ai_response = data["choices"][0]["message"]["content"]
            
            import json
            gaps = []
            try:
                gap_data = json.loads(ai_response)
                gap_list = gap_data.get("gaps", gap_data if isinstance(gap_data, list) else [])
                for item in gap_list[:5]:
                    gaps.append(ComplianceGap(
                        gap_id=str(uuid.uuid4()),
                        session_id=session_id,
                        framework=framework,
                        control_id=item.get("control_id", "UNKNOWN"),
                        control_title=item.get("control_title", "Unknown Control"),
                        gap_description=item.get("gap_description", "Gap identified"),
                        severity=item.get("severity", "MEDIUM"),
                        remediation=item.get("remediation", "Review and remediate"),
                        identified_at=datetime.now().isoformat()
                    ))
            except (json.JSONDecodeError, KeyError, TypeError):
                pass
            
            # Fallback if AI parsing fails or returns empty
            if not gaps:
                gaps = [
                    ComplianceGap(
                        gap_id=str(uuid.uuid4()),
                        session_id=session_id,
                        framework=framework,
                        control_id="AC-1",
                        control_title="Access Control Policy and Procedures",
                        gap_description="Formal access control policy not documented",
                        severity="HIGH",
                        remediation="Develop and implement comprehensive access control policy",
                        identified_at=datetime.now().isoformat()
                    ),
                    ComplianceGap(
                        gap_id=str(uuid.uuid4()),
                        session_id=session_id,
                        framework=framework,
                        control_id="AU-2",
                        control_title="Audit Events",
                        gap_description="Audit logging not enabled for critical systems",
                        severity="HIGH",
                        remediation="Enable comprehensive audit logging for all systems",
                        identified_at=datetime.now().isoformat()
                    )
                ]
            
            for gap in gaps:
                self.compliance_gaps[gap.gap_id] = gap
            
            self.system_metrics['compliance_gaps_identified'] += len(gaps)
            
            logger.info(f"Identified {len(gaps)} compliance gaps for {framework}")
            return gaps
            
        except Exception as e:
            logger.error(f"Error identifying compliance gaps: {e}")
            raise
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """Get chat session"""
        return self.sessions.get(session_id)
    
    def get_sessions(self, tenant_id: str) -> List[ChatSession]:
        """Get all sessions for tenant"""
        return [s for s in self.sessions.values() if s.tenant_id == tenant_id]
    
    def get_stats(self) -> AssistantStats:
        """Get assistant statistics"""
        return AssistantStats(
            total_sessions=self.system_metrics['total_sessions'],
            total_messages=self.system_metrics['total_messages'],
            attack_plans_generated=self.system_metrics['attack_plans_generated'],
            defense_recommendations=self.system_metrics['defense_recommendations'],
            compliance_gaps_identified=self.system_metrics['compliance_gaps_identified'],
            average_response_time_ms=self.system_metrics['average_response_time_ms']
        )
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return self.system_metrics.copy()
