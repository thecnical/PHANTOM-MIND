"""
PHANTOM MIND v5.0 - Compliance Engine API Routes
REST API endpoints for compliance reporting
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from loguru import logger

from models.compliance import (
    ComplianceControl, ComplianceReport, DailyBriefing, ComplianceAuditLog,
    ComplianceFramework, ControlStatus, ComplianceStats
)
from engines.compliance_engine import ComplianceEngine
from config import Config

router = APIRouter(prefix="/api/compliance", tags=["compliance"])

# Global engine instance (initialized in main.py)
compliance_engine: Optional[ComplianceEngine] = None


def get_compliance_engine() -> ComplianceEngine:
    """Dependency injection for compliance engine"""
    global compliance_engine
    if compliance_engine is None:
        raise HTTPException(status_code=503, detail="Compliance Engine not initialized")
    return compliance_engine


@router.get("/controls", response_model=List[ComplianceControl])
async def get_compliance_controls(
    framework: Optional[ComplianceFramework] = Query(None),
    status: Optional[ControlStatus] = Query(None),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get compliance controls, optionally filtered"""
    try:
        controls = engine.get_controls(framework, status)
        return controls
    except Exception as e:
        logger.error(f"Error getting controls: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/controls/{control_id}", response_model=ComplianceControl)
async def get_compliance_control(
    control_id: str,
    framework: ComplianceFramework = Query(...),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get specific compliance control"""
    try:
        key = f"{framework.value}_{control_id}"
        control = engine.controls.get(key)
        if not control:
            raise HTTPException(status_code=404, detail="Control not found")
        return control
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting control: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/controls/{control_id}")
async def update_compliance_control(
    control_id: str,
    framework: ComplianceFramework = Query(...),
    status: ControlStatus = Query(...),
    evidence: List[str] = Query([]),
    notes: Optional[str] = Query(None),
    tenant_id: str = Query(...),
    performed_by: str = Query(...),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Update compliance control status"""
    try:
        control = engine.update_control_status(
            control_id, framework, status, evidence, notes, tenant_id, performed_by
        )
        return control
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating control: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reports", response_model=ComplianceReport)
async def generate_compliance_report(
    framework: ComplianceFramework = Query(...),
    tenant_id: str = Query(...),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Generate compliance report for framework"""
    try:
        report = await engine.generate_compliance_report(framework, tenant_id)
        return report
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports", response_model=List[ComplianceReport])
async def get_compliance_reports(
    tenant_id: Optional[str] = Query(None),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get compliance reports, optionally filtered by tenant"""
    try:
        reports = engine.get_reports(tenant_id)
        return reports
    except Exception as e:
        logger.error(f"Error getting reports: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reports/{report_id}", response_model=ComplianceReport)
async def get_compliance_report(
    report_id: str,
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get specific compliance report"""
    try:
        report = engine.reports.get(report_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/briefings", response_model=DailyBriefing)
async def generate_daily_briefing(
    tenant_id: str = Query(...),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Generate daily security briefing"""
    try:
        briefing = await engine.generate_daily_briefing(tenant_id)
        return briefing
    except Exception as e:
        logger.error(f"Error generating briefing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/briefings", response_model=List[DailyBriefing])
async def get_daily_briefings(
    tenant_id: Optional[str] = Query(None),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get daily briefings, optionally filtered by tenant"""
    try:
        briefings = engine.get_briefings(tenant_id)
        return briefings
    except Exception as e:
        logger.error(f"Error getting briefings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/briefings/{briefing_id}", response_model=DailyBriefing)
async def get_daily_briefing(
    briefing_id: str,
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get specific daily briefing"""
    try:
        briefing = engine.briefings.get(briefing_id)
        if not briefing:
            raise HTTPException(status_code=404, detail="Briefing not found")
        return briefing
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting briefing: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/audit-logs", response_model=List[ComplianceAuditLog])
async def get_audit_logs(
    tenant_id: Optional[str] = Query(None),
    engine: ComplianceEngine = Depends(get_compliance_engine)
):
    """Get compliance audit logs, optionally filtered by tenant"""
    try:
        logs = engine.get_audit_logs(tenant_id)
        return logs
    except Exception as e:
        logger.error(f"Error getting audit logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats", response_model=ComplianceStats)
async def get_compliance_stats(engine: ComplianceEngine = Depends(get_compliance_engine)):
    """Get compliance statistics"""
    try:
        stats = engine.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting compliance stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_compliance_metrics(engine: ComplianceEngine = Depends(get_compliance_engine)):
    """Get compliance system metrics"""
    try:
        metrics = await engine.get_system_metrics()
        return metrics
    except Exception as e:
        logger.error(f"Error getting compliance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/frameworks")
async def get_frameworks():
    """Get list of supported compliance frameworks"""
    return {
        "frameworks": [
            {
                "value": "soc2",
                "name": "SOC 2 Type II",
                "description": "Service Organization Control 2"
            },
            {
                "value": "iso27001",
                "name": "ISO 27001",
                "description": "Information Security Management System"
            },
            {
                "value": "nist_csf",
                "name": "NIST CSF",
                "description": "Cybersecurity Framework"
            },
            {
                "value": "pci_dss",
                "name": "PCI DSS",
                "description": "Payment Card Industry Data Security Standard"
            }
        ]
    }
