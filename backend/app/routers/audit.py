from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_supervisor
from app.models.models import AuditLog, User
from app.schemas.schemas import AuditLogOut

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("", response_model=list[AuditLogOut])
async def list_audit_log(
    current_user: User = Depends(require_supervisor),
    db: AsyncSession = Depends(get_db),
):
    """FR-23: allow a supervisor to view the audit log of past searches.
    FR-22 is enforced structurally — no update/delete endpoint exists for this table."""
    result = await db.execute(
        select(AuditLog, User.username)
        .join(User, AuditLog.user_id == User.user_id)
        .order_by(AuditLog.timestamp.desc())
    )
    rows = result.all()

    output = []
    for log, username in rows:
        item = AuditLogOut.model_validate(log)
        item.username = username
        output.append(item)
    return output
