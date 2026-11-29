from fastapi import FastAPI
from sqlalchemy import text
from app.api.routes import router
from app.core.config import get_settings
from app.core.db import engine

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0",
              description="Multi-tenant AI operations platform API")
app.include_router(router)

@app.get("/health/live", tags=["health"])
def live() -> dict:
    return {"status": "ok"}

@app.get("/health/ready", tags=["health"])
def ready() -> dict:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "ready"}
