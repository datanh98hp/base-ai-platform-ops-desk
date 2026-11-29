from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.core.tenant import get_tenant_context

router = APIRouter(prefix="/v1")

@router.get("/me")
def read_me(tenant: dict = Depends(get_tenant_context)) -> dict:
    return {"user_id": str(tenant["user_id"]), "tenant_id": str(tenant["tenant_id"]), "role": tenant["role"]}

@router.get("/tenant/health")
def tenant_health(tenant: dict = Depends(get_tenant_context), db: Session = Depends(get_db)) -> dict:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "tenant_id": str(tenant["tenant_id"])}
