from uuid import UUID
from fastapi import Depends, Header, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.auth import get_current_user_id
from app.core.db import get_db

def resolve_membership(db: Session, user_id: UUID, tenant_id: UUID) -> dict:
    # Client-supplied tenant ID is only a selector. Membership is checked server-side.
    db.execute(text("SELECT set_config('app.user_id', :user_id, true)"), {"user_id": str(user_id)})
    db.execute(text("SELECT set_config('app.tenant_id', :tenant_id, true)"), {"tenant_id": str(tenant_id)})
    row = db.execute(
        text("SELECT role, status FROM memberships WHERE tenant_id = :tenant_id AND user_id = :user_id"),
        {"tenant_id": tenant_id, "user_id": user_id},
    ).mappings().first()
    if row is None or row["status"] != "active":
        raise HTTPException(status_code=403, detail="User is not an active member of this tenant")
    return {"user_id": user_id, "tenant_id": tenant_id, "role": row["role"]}

def get_tenant_context(
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    user_id: UUID = Depends(get_current_user_id),
    db: Session = Depends(get_db),
) -> dict:
    if not x_tenant_id:
        raise HTTPException(status_code=400, detail="X-Tenant-ID header is required")
    try:
        tenant_id = UUID(x_tenant_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="X-Tenant-ID must be a UUID") from exc
    return resolve_membership(db, user_id, tenant_id)
