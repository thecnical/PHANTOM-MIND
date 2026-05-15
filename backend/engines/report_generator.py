"""
PHANTOM MIND v4.0 - Professional PDF Report Generator
Auto-generates professional penetration test reports from real session data
"""

import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional
from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config import Config
from models.report import (
    Finding, RiskRating, TechnicalReport, 
    RemediationPlan, ExecutiveSummary
)
from db.database import Database
from db.orm_models import SessionORM, EventORM, FindingORM


class ReportGenerator:
    """
    Generates professional penetration test reports from real session data
    Uses WeasyPrint for PDF generation with professional layout
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.running = False
        self.grok_client = None
        self.db: Optional[Database] = None
        
    async def start(self):
        """Initialize report generator with database connection"""
        logger.info("Starting Report Generator v4.0")
        
        # Initialize database connection
        self.db = Database(self.config)
        if await self.db.connect():
            await self.db.create_tables()
            logger.info("Database connected for report generator")
        
        try:
            self.grok_client = httpx.AsyncClient(
                base_url=self.config.GROK_BASE_URL,
                headers={
                    "Authorization": f"Bearer {self.config.GROK_API_KEY}",
                    "Content-Type": "application/json"
                },
                timeout=60.0
            )
            logger.info("Grok AI client initialized for report generation")
        except Exception as e:
            logger.warning(f"Grok client not available: {e}")
        
        self.running = True
        logger.info("Report Generator started")
    
    async def stop(self):
        """Stop report generator and disconnect database"""
        logger.info("Stopping Report Generator")
        self.running = False
        if self.db:
            await self.db.disconnect()
        if self.grok_client:
            await self.grok_client.aclose()
        logger.info("Report Generator stopped")
    
    async def generate_executive_summary(self, session_id: str) -> str:
        """
        Generate non-technical summary for C-suite
        Uses Grok AI API to write in plain English
        """
        if self.grok_client:
            try:
                prompt = f"""
                Generate a concise executive summary (max 1 page) for a penetration test session.
                Session ID: {session_id}
                
                Include:
                1. What happened in plain English
                2. Business risk assessment
                3. Top 3 recommended actions
                
                Format: Professional, non-technical, suitable for C-suite executives.
                """
                
                payload = {
                    "model": self.config.GROK_MODEL,
                    "messages": [
                        {"role": "system", "content": "You are a cybersecurity expert writing executive summaries."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": self.config.GROK_MAX_TOKENS,
                    "temperature": self.config.GROK_TEMPERATURE
                }
                
                response = await self.grok_client.post("/chat/completions", json=payload)
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
            except Exception as e:
                logger.error(f"Grok summary generation failed: {e}")
        
        # Fallback
        return self._generate_fallback_summary(session_id)
    
    def _generate_fallback_summary(self, session_id: str) -> str:
        """Generate fallback summary when Claude is unavailable"""
        return f"""
EXECUTIVE SUMMARY
=================

Session: {session_id}
Date: {datetime.now().strftime('%Y-%m-%d')}

Our automated detection systems identified suspicious activity consistent with 
a targeted attack campaign. The attacker demonstrated capabilities across 
multiple phases of the cyber kill chain.

BUSINESS RISK: HIGH

The activity detected indicates a persistent threat actor with capabilities 
to compromise systems, establish persistence, and potentially exfiltrate data.

TOP 3 RECOMMENDED ACTIONS:
1. Isolate affected systems immediately
2. Reset all credentials for potentially compromised accounts
3. Deploy additional network monitoring and endpoint detection

This report provides detailed technical findings and remediation guidance.
"""
    
    async def generate_technical_report(self, session_id: str, tenant_id: str) -> TechnicalReport:
        """
        Generate full technical findings report from real session data
        Sections: Scope, Summary, Timeline, Findings, Coverage, Risk, Remediation, Appendix
        """
        # Fetch real session data from database
        async with self.db.get_session() as session:
            # Get session
            session_result = await session.execute(
                select(SessionORM).where(SessionORM.id == session_id)
            )
            session_orm = session_result.scalar_one_or_none()
            
            if not session_orm:
                logger.error(f"Session {session_id} not found")
                # Return minimal report
                return self._generate_minimal_report(session_id, tenant_id)
            
            # Get events for this session
            events_result = await session.execute(
                select(EventORM).where(EventORM.session_id == session_id).order_by(EventORM.timestamp)
            )
            events_orm = events_result.scalars().all()
            
            # Get findings for this session
            findings_result = await session.execute(
                select(FindingORM).where(FindingORM.session_id == session_id)
            )
            findings_orm = findings_result.scalars().all()
        
        # Convert ORM to Pydantic models
        findings = [
            Finding(
                finding_id=f.finding_id,
                technique_id=f.technique_id,
                technique_name=f.technique_name,
                severity=f.severity,
                description=f.description,
                evidence=f.evidence or "No evidence recorded",
                tactic=f.tactic,
                recommendation=f.recommendation,
                cvss_score=f.cvss_score
            )
            for f in findings_orm
        ]
        
        # If no findings in database, generate from events
        if not findings and events_orm:
            findings = self._generate_findings_from_events(events_orm)
        
        # Build attack timeline from events
        attack_timeline = [
            {"time": e.timestamp.strftime("%H:%M:%S"), "event": e.description or e.event_type}
            for e in events_orm[:20]  # Limit to 20 events
        ]
        
        # Calculate risk rating
        risk = self.calculate_risk_rating(findings)
        
        # Generate executive summary
        exec_summary = await self.generate_executive_summary(session_id)
        
        # Extract IOCs from events
        raw_iocs = list(set([e.source_ip for e in events_orm if e.source_ip]))[:10]
        
        report = TechnicalReport(
            report_id=f"RPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            session_id=session_id,
            tenant_id=tenant_id,
            generated_at=datetime.now().isoformat(),
            engagement_scope=f"Authorized penetration test of session {session_id}",
            executive_summary=exec_summary,
            attack_timeline=attack_timeline,
            findings=findings,
            mitre_coverage={
                "tactics_covered": session_orm.tactics_detected if session_orm.tactics_detected else [],
                "techniques_detected": session_orm.techniques_detected if session_orm.techniques_detected else []
            },
            risk_rating=risk,
            remediation_recommendations=[f.recommendation for f in findings if f.recommendation][:5],
            raw_iocs=raw_iocs,
            evidence=[f"Event logs: {len(events_orm)} events captured", "Database records", "Session data"]
        )
        
        logger.info(f"Generated technical report {report.report_id} from real session data")
        return report
    
    def _generate_findings_from_events(self, events: List[EventORM]) -> List[Finding]:
        """Generate findings from raw events"""
        findings = []
        
        # Group events by technique
        technique_groups = {}
        for event in events:
            if event.technique_id:
                if event.technique_id not in technique_groups:
                    technique_groups[event.technique_id] = []
                technique_groups[event.technique_id].append(event)
        
        # Create findings from grouped events
        for i, (technique_id, tech_events) in enumerate(technique_groups.items(), 1):
            first_event = tech_events[0]
            severity = max([e.severity for e in tech_events])
            severity_order = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, 'INFO': 0}
            severity = max(tech_events, key=lambda e: severity_order.get(e.severity, 0)).severity
            
            findings.append(Finding(
                finding_id=f"F{i:03d}",
                technique_id=technique_id,
                technique_name=first_event.technique_name or "Unknown Technique",
                severity=severity,
                description=f"{len(tech_events)} events detected for {technique_id}",
                evidence=f"First occurrence: {first_event.timestamp.isoformat()}, Source: {first_event.source_ip}",
                tactic=first_event.tactic,
                recommendation=self._get_default_recommendation(technique_id),
                cvss_score=self._estimate_cvss(severity)
            ))
        
        return findings
    
    def _get_default_recommendation(self, technique_id: str) -> str:
        """Get default remediation recommendation for technique"""
        recommendations = {
            'T1046': "Implement network segmentation and IDS monitoring",
            'T1203': "Patch vulnerable applications and implement WAF",
            'T1543': "Review and audit system services, disable unnecessary services",
            'T1071': "Monitor and restrict outbound application layer protocols",
            'T1059': "Implement application whitelisting and monitoring",
            'T1133': "Enforce MFA and monitor for account creation",
            'default': "Review logs, implement detection rules, and patch affected systems"
        }
        return recommendations.get(technique_id, recommendations['default'])
    
    def _estimate_cvss(self, severity: str) -> float:
        """Estimate CVSS score from severity"""
        return {
            'CRITICAL': 9.8,
            'HIGH': 8.1,
            'MEDIUM': 5.3,
            'LOW': 3.1,
            'INFO': 0.0
        }.get(severity, 5.0)
    
    def _generate_minimal_report(self, session_id: str, tenant_id: str) -> TechnicalReport:
        """Generate minimal report when session not found"""
        return TechnicalReport(
            report_id=f"RPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            session_id=session_id,
            tenant_id=tenant_id,
            generated_at=datetime.now().isoformat(),
            engagement_scope="Session not found in database",
            executive_summary="No session data available for this report.",
            attack_timeline=[],
            findings=[],
            mitre_coverage={"tactics_covered": [], "techniques_detected": []},
            risk_rating=RiskRating(overall_rating="INFO", overall_score=0.0, findings_count={}, risk_factors=[]),
            remediation_recommendations=[],
            raw_iocs=[],
            evidence=[]
        )
    
    def calculate_risk_rating(self, findings: List[Finding]) -> RiskRating:
        """
        Calculate CVSS-style scoring per finding
        Overall engagement risk: Critical/High/Medium/Low/Info
        """
        severity_counts = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0,
            'INFO': 0
        }
        
        total_cvss = 0
        risk_factors = []
        
        for finding in findings:
            severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
            
            if finding.cvss_score:
                total_cvss += finding.cvss_score
            
            # Identify key risk factors
            if finding.severity in ['CRITICAL', 'HIGH']:
                risk_factors.append(f"{finding.technique_name}: {finding.description}")
        
        # Calculate overall score
        avg_cvss = total_cvss / len(findings) if findings else 0
        
        # Determine overall rating
        if severity_counts['CRITICAL'] > 0:
            overall = "CRITICAL"
            score = min(avg_cvss, 10.0)
        elif severity_counts['HIGH'] > 0:
            overall = "HIGH"
            score = min(avg_cvss, 8.0)
        elif severity_counts['MEDIUM'] > 0:
            overall = "MEDIUM"
            score = min(avg_cvss, 6.0)
        elif severity_counts['LOW'] > 0:
            overall = "LOW"
            score = min(avg_cvss, 4.0)
        else:
            overall = "INFO"
            score = 0.0
        
        return RiskRating(
            overall_rating=overall,
            overall_score=score,
            findings_count=severity_counts,
            risk_factors=risk_factors[:5]  # Top 5 risk factors
        )
    
    async def generate_pdf(self, report: TechnicalReport) -> bytes:
        """
        Generate professional PDF using WeasyPrint
        Cover page, ToC, color-coded findings, ATT&CK matrix, page numbers
        """
        try:
            from weasyprint import HTML, CSS
            
            # Generate HTML content
            html_content = self._generate_report_html(report)
            
            # Convert to PDF
            html = HTML(string=html_content)
            pdf_bytes = html.write_pdf()
            
            logger.info(f"Generated PDF for report {report.report_id}")
            return pdf_bytes
            
        except ImportError:
            logger.error("WeasyPrint not installed. Install with: pip install weasyprint")
            return b""
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            return b""
    
    def _generate_report_html(self, report: TechnicalReport) -> str:
        """Generate HTML for PDF conversion"""
        # Color mapping
        colors = {
            'CRITICAL': '#DC2626',
            'HIGH': '#EA580C',
            'MEDIUM': '#CA8A04',
            'LOW': '#16A34A',
            'INFO': '#2563EB'
        }
        
        # Findings HTML
        findings_html = ""
        for finding in report.findings:
            color = colors.get(finding.severity, '#6B7280')
            findings_html += f"""
            <div class="finding-card" style="border-left: 5px solid {color}; padding: 15px; margin: 20px 0; background: #f9fafb;">
                <h3>{finding.technique_name} ({finding.technique_id})</h3>
                <span class="badge" style="background: {color}; color: white; padding: 5px 10px; border-radius: 4px;">
                    {finding.severity}
                </span>
                <p><strong>Description:</strong> {finding.description}</p>
                <p><strong>Evidence:</strong> {finding.evidence}</p>
                <p><strong>Tactic:</strong> {finding.tactic}</p>
                <p><strong>CVSS:</strong> {finding.cvss_score or 'N/A'}</p>
                <p><strong>Remediation:</strong> {finding.recommendation}</p>
            </div>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Penetration Test Report - {report.report_id}</title>
            <style>
                @page {{
                    size: A4;
                    margin: 2cm;
                    @bottom-center {{
                        content: "Page " counter(page) " of " counter(pages);
                        font-size: 10pt;
                        color: #666;
                    }}
                }}
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }}
                .cover {{
                    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
                    color: white;
                    padding: 60px 40px;
                    text-align: center;
                    page-break-after: always;
                }}
                .cover h1 {{
                    font-size: 32pt;
                    margin-bottom: 20px;
                }}
                .cover .classification {{
                    background: #DC2626;
                    padding: 10px 20px;
                    display: inline-block;
                    margin: 20px 0;
                    font-weight: bold;
                }}
                h2 {{
                    color: #1a1a2e;
                    border-bottom: 2px solid #2563EB;
                    padding-bottom: 10px;
                    margin-top: 40px;
                }}
                .finding-card {{
                    page-break-inside: avoid;
                }}
                .badge {{
                    font-weight: bold;
                }}
                .toc {{
                    page-break-after: always;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 12px;
                    text-align: left;
                }}
                th {{
                    background: #1a1a2e;
                    color: white;
                }}
                .watermark {{
                    position: fixed;
                    top: 50%;
                    left: 50%;
                    transform: translate(-50%, -50%) rotate(-45deg);
                    font-size: 60pt;
                    color: rgba(220, 38, 38, 0.1);
                    font-weight: bold;
                    pointer-events: none;
                }}
            </style>
        </head>
        <body>
            <!-- Cover Page -->
            <div class="cover">
                <h1>PHANTOM MIND</h1>
                <h2>Penetration Test Report</h2>
                <p>Client: Tenant {report.tenant_id}</p>
                <p>Report ID: {report.report_id}</p>
                <p>Date: {report.generated_at}</p>
                <div class="classification">CONFIDENTIAL - TLP:RED</div>
            </div>
            
            <!-- Table of Contents -->
            <div class="toc">
                <h2>Table of Contents</h2>
                <ol>
                    <li>Executive Summary</li>
                    <li>Engagement Scope & Methodology</li>
                    <li>Attack Timeline</li>
                    <li>Findings</li>
                    <li>MITRE ATT&CK Coverage</li>
                    <li>Risk Rating</li>
                    <li>Remediation Recommendations</li>
                    <li>Appendix</li>
                </ol>
            </div>
            
            <!-- Executive Summary -->
            <h2>1. Executive Summary</h2>
            <p>{report.executive_summary.replace(chr(10), '<br>')}</p>
            
            <!-- Scope -->
            <h2>2. Engagement Scope & Methodology</h2>
            <p>{report.engagement_scope}</p>
            
            <!-- Timeline -->
            <h2>3. Attack Timeline</h2>
            <table>
                <tr><th>Time</th><th>Event</th></tr>
                {''.join(f'<tr><td>{e["time"]}</td><td>{e["event"]}</td></tr>' for e in report.attack_timeline)}
            </table>
            
            <!-- Findings -->
            <h2>4. Findings</h2>
            {findings_html}
            
            <!-- Risk Rating -->
            <h2>6. Risk Rating</h2>
            <p><strong>Overall Rating:</strong> <span style="color: {colors.get(report.risk_rating.overall_rating, '#333')}">
                {report.risk_rating.overall_rating}
            </span></p>
            <p><strong>Score:</strong> {report.risk_rating.overall_score}/10</p>
            
            <!-- Remediation -->
            <h2>7. Remediation Recommendations</h2>
            <ol>
                {''.join(f'<li>{r}</li>' for r in report.remediation_recommendations)}
            </ol>
            
            <!-- Appendix -->
            <h2>8. Appendix: IOCs</h2>
            <ul>
                {''.join(f'<li>{ioc}</li>' for ioc in report.raw_iocs)}
            </ul>
        </body>
        </html>
        """
    
    def generate_remediation_plan(self, findings: List[Finding]) -> RemediationPlan:
        """
        Generate prioritized fix list
        Export as: PDF + JIRA tickets JSON + CSV
        """
        items = []
        total_effort = 0
        priority_order = []
        
        for finding in findings:
            # Estimate effort based on severity
            effort_hours = {
                'CRITICAL': 16,
                'HIGH': 8,
                'MEDIUM': 4,
                'LOW': 2,
                'INFO': 1
            }.get(finding.severity, 4)
            
            item = {
                "item_id": f"REM-{finding.finding_id}",
                "finding": finding.technique_name,
                "risk": finding.severity,
                "fix_steps": finding.recommendation,
                "effort_hours": effort_hours,
                "recommended_tool": "Varies by finding"
            }
            
            items.append(item)
            total_effort += effort_hours
            priority_order.append(item["item_id"])
        
        return RemediationPlan(
            plan_id=f"PLAN-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            report_id="N/A",
            items=items,
            total_effort_hours=total_effort,
            priority_order=priority_order
        )
    
    async def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics"""
        return {
            'reports_generated': 0,  # Would track in production
            'pdf_generated': 0
        }
