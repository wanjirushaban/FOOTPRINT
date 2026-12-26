import asyncio
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.models import User, CaseQuery, ModuleResult, Correlation, RiskSummary
from app.modules.registry import MODULE_REGISTRY
from app.schemas.schemas import (
    CaseQueryCreate, CaseQueryOut, InvestigationReport,
    ModuleResultOut, CorrelationOut, RiskSummaryOut,
)
from app.services.correlation import correlate_results
from app.services.risk import calculate_risk
from app.services.audit import log_action

router = APIRouter(prefix="/api/investigations", tags=["investigations"])


@router.post("", response_model=InvestigationReport, status_code=201)
async def run_investigation(
    payload: CaseQueryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Implements SDS 4.5 RunInvestigation pseudocode:
    Step 1: validate (done via Pydantic schema)
    Step 2: create case record + audit entry
    Step 3: dispatch modules in parallel (FR-10)
    Step 4: correlate results (FR-13, FR-14)
    Step 5: calculate risk (FR-15, FR-16)
    Step 6: generate + return report (FR-17, FR-18)
    """
    # Step 2: create case record, persisted immediately (FR-26 — no record lost if interrupted)
    query = CaseQuery(
        user_id=current_user.user_id,
        identifier_value=payload.identifier_value,
        identifier_type=payload.identifier_type,
        modules_selected=payload.modules_selected,
        status="running",
    )
    db.add(query)
    await db.commit()
    await db.refresh(query)

    await log_action(db, current_user.user_id, "search_started", query_id=query.query_id)

    # Step 3: dispatch modules in parallel (FR-10, FR-11 partial-failure handling)
    async def run_module(module_name: str):
        module = MODULE_REGISTRY.get(module_name)
        if module is None:
            return module_name, None
        result = await module.run(payload.identifier_value, payload.identifier_type)
        return module_name, result

    tasks = [run_module(m) for m in payload.modules_selected]
    outcomes = await asyncio.gather(*tasks, return_exceptions=False)

    stored_results = []
    for module_name, result in outcomes:
        if result is None:
            continue
        row = ModuleResult(
            query_id=query.query_id,
            module_name=result.module_name,
            raw_data=result.raw_data,
            normalised_data=result.normalised_data,
            status=result.status,
            returned_at=result.returned_at,
        )
        db.add(row)
        stored_results.append(row)

    await db.commit()
    for row in stored_results:
        await db.refresh(row)

    # Step 4: correlate results (FR-13, FR-14)
    results_for_correlation = [
        {"module_name": r.module_name, "normalised_data": r.normalised_data}
        for r in stored_results if r.status == "success"
    ]
    patterns = correlate_results(results_for_correlation)

    stored_correlations = []
    for p in patterns:
        corr = Correlation(
            query_id=query.query_id,
            pattern_type=p["pattern_type"],
            matched_value=p["matched_value"],
            sources_matched=p["sources_matched"],
        )
        db.add(corr)
        stored_correlations.append(corr)

    await db.commit()
    for c in stored_correlations:
        await db.refresh(c)

    # Step 5: calculate risk (FR-15, FR-16)
    risk_data = calculate_risk(results_for_correlation, patterns)
    risk = RiskSummary(
        query_id=query.query_id,
        risk_score=risk_data["risk_score"],
        key_findings=risk_data["key_findings"],
    )
    db.add(risk)

    query.status = "complete"
    await log_action(db, current_user.user_id, "search_completed", query_id=query.query_id, commit=False)
    await db.commit()
    await db.refresh(risk)
    await db.refresh(query)

    # Step 6: return the combined report (FR-18)
    return InvestigationReport(
        query=CaseQueryOut.model_validate(query),
        results=[ModuleResultOut.model_validate(r) for r in stored_results],
        correlations=[CorrelationOut.model_validate(c) for c in stored_correlations],
        risk=RiskSummaryOut.model_validate(risk),
    )


@router.get("", response_model=list[CaseQueryOut])
async def list_investigations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role == "supervisor":
        result = await db.execute(select(CaseQuery).order_by(CaseQuery.created_at.desc()))
    else:
        result = await db.execute(
            select(CaseQuery)
            .where(CaseQuery.user_id == current_user.user_id)
            .order_by(CaseQuery.created_at.desc())
        )
    return result.scalars().all()


@router.get("/{query_id}", response_model=InvestigationReport)
async def get_investigation(
    query_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(CaseQuery).where(CaseQuery.query_id == query_id))
    query = result.scalar_one_or_none()
    if not query:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if current_user.role != "supervisor" and query.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Not authorised to view this investigation")

    results = (await db.execute(select(ModuleResult).where(ModuleResult.query_id == query_id))).scalars().all()
    correlations = (await db.execute(select(Correlation).where(Correlation.query_id == query_id))).scalars().all()
    risk = (await db.execute(select(RiskSummary).where(RiskSummary.query_id == query_id))).scalar_one_or_none()

    return InvestigationReport(
        query=CaseQueryOut.model_validate(query),
        results=[ModuleResultOut.model_validate(r) for r in results],
        correlations=[CorrelationOut.model_validate(c) for c in correlations],
        risk=RiskSummaryOut.model_validate(risk) if risk else None,
    )
