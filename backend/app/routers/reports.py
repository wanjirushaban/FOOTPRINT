import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, CaseQuery, ModuleResult, Correlation, RiskSummary, Report
from app.services.report_export import generate_pdf_report
from app.services.audit import log_action

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/{query_id}/export")
async def export_report(
    query_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """FR-19: export the completed report as a downloadable file (PDF)."""
    query = (await db.execute(select(CaseQuery).where(CaseQuery.query_id == query_id))).scalar_one_or_none()
    if not query:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if current_user.role != "supervisor" and query.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Not authorised to export this report")

    results = (await db.execute(select(ModuleResult).where(ModuleResult.query_id == query_id))).scalars().all()
    correlations = (await db.execute(select(Correlation).where(Correlation.query_id == query_id))).scalars().all()
    risk = (await db.execute(select(RiskSummary).where(RiskSummary.query_id == query_id))).scalar_one_or_none()

    file_path = generate_pdf_report(query, results, correlations, risk)

    report = Report(query_id=query_id, file_path=file_path, exported_by=current_user.user_id)
    db.add(report)
    await log_action(db, current_user.user_id, "report_exported", query_id=query_id, commit=False)
    await db.commit()
    await db.refresh(report)

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"footprint_report_{query_id}.pdf",
    )
