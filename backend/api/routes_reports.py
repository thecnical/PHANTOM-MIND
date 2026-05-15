"""
PHANTOM MIND v4.0 - Report Generation API Routes
"""

from fastapi import APIRouter, HTTPException, Response
from typing import List, Optional
from datetime import datetime
from loguru import logger

from models.report import TechnicalReport, RemediationPlan


router = APIRouter(prefix="/api/reports", tags=["reports"])


# In-memory storage
reports: dict = {}


@router.post("/generate/{session_id}")
async def generate_report(session_id: str, tenant_id: str):
    """Generate a new report for a session"""
    from engines.report_generator import ReportGenerator
    from config import Config
    
    generator = ReportGenerator(Config)
    await generator.start()
    
    try:
        report = await generator.generate_technical_report(session_id, tenant_id)
        reports[report.report_id] = report
        
        logger.info(f"Generated report {report.report_id} for session {session_id}")
        
        return {
            "report_id": report.report_id,
            "session_id": session_id,
            "generated_at": report.generated_at,
            "risk_rating": report.risk_rating.overall_rating,
            "findings_count": len(report.findings)
        }
    finally:
        await generator.stop()


@router.get("/{report_id}")
async def get_report(report_id: str):
    """Get report details"""
    if report_id not in reports:
        raise HTTPException(status_code=404, detail="Report not found")
    
    report = reports[report_id]
    return report.model_dump()


@router.get("/{report_id}/pdf")
async def get_report_pdf(report_id: str):
    """Download report as PDF"""
    if report_id not in reports:
        raise HTTPException(status_code=404, detail="Report not found")
    
    from engines.report_generator import ReportGenerator
    from config import Config
    
    generator = ReportGenerator(Config)
    await generator.start()
    
    try:
        report = reports[report_id]
        pdf_bytes = await generator.generate_pdf(report)
        
        if not pdf_bytes:
            raise HTTPException(status_code=500, detail="PDF generation failed")
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=phantom_mind_report_{report_id}.pdf"
            }
        )
    finally:
        await generator.stop()


@router.get("/list")
async def list_reports(
    tenant_id: Optional[str] = None,
    session_id: Optional[str] = None
):
    """List all generated reports"""
    result = []
    
    for report_id, report in reports.items():
        if tenant_id and report.tenant_id != tenant_id:
            continue
        if session_id and report.session_id != session_id:
            continue
        
        result.append({
            "report_id": report_id,
            "session_id": report.session_id,
            "tenant_id": report.tenant_id,
            "generated_at": report.generated_at,
            "risk_rating": report.risk_rating.overall_rating,
            "findings_count": len(report.findings)
        })
    
    return result


@router.get("/{report_id}/remediation")
async def get_remediation_plan(report_id: str):
    """Get remediation plan for a report"""
    if report_id not in reports:
        raise HTTPException(status_code=404, detail="Report not found")
    
    from engines.report_generator import ReportGenerator
    from config import Config
    
    generator = ReportGenerator(Config)
    
    report = reports[report_id]
    plan = generator.generate_remediation_plan(report.findings)
    plan.report_id = report_id
    
    return plan.model_dump()
