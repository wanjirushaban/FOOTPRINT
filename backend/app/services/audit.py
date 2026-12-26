import uuid
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import AuditLog


async def log_action(
    db: AsyncSession,
    user_id: uuid.UUID,
    action: str,
    query_id: Optional[uuid.UUID] = None,
    commit: bool = True,
):
    entry = AuditLog(user_id=user_id, query_id=query_id, action=action)
    db.add(entry)
    if commit:
        await db.commit()
    return entry
