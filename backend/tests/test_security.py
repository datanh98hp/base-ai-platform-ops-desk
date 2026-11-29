from datetime import UTC, datetime, timedelta
from uuid import uuid4
import jwt
import pytest
from fastapi import HTTPException
from app.core.auth import get_current_user_id
from app.core.config import get_settings
from app.core.tenant import resolve_membership

class Result:
    def __init__(self, row):
        self.row = row
    def mappings(self):
        return self
    def first(self):
        return self.row

class FakeDB:
    def __init__(self, row):
        self.row = row
        self.calls = []
    def execute(self, statement, params=None):
        sql = str(statement)
        self.calls.append((sql, params))
        return Result(self.row if "FROM memberships" in sql else None)

def token_for(user_id):
    s = get_settings()
    now = datetime.now(UTC)
    return jwt.encode({"sub": str(user_id), "iss": s.jwt_issuer, "aud": s.jwt_audience,
                       "iat": now, "exp": now + timedelta(minutes=5)},
                      s.jwt_secret, algorithm=s.jwt_algorithm)

def test_valid_bearer_token_resolves_subject():
    user_id = uuid4()
    class Credentials:
        scheme = "Bearer"
        credentials = token_for(user_id)
    assert get_current_user_id(Credentials()) == user_id

def test_missing_token_is_rejected():
    with pytest.raises(HTTPException) as exc:
        get_current_user_id(None)
    assert exc.value.status_code == 401

def test_membership_is_verified_server_side():
    user_id, tenant_id = uuid4(), uuid4()
    db = FakeDB({"role": "admin", "status": "active"})
    principal = resolve_membership(db, user_id, tenant_id)
    assert principal["tenant_id"] == tenant_id
    assert principal["role"] == "admin"
    membership_params = next(p for sql, p in db.calls if "FROM memberships" in sql)
    assert membership_params == {"tenant_id": tenant_id, "user_id": user_id}

def test_non_member_is_forbidden():
    with pytest.raises(HTTPException) as exc:
        resolve_membership(FakeDB(None), uuid4(), uuid4())
    assert exc.value.status_code == 403

def test_inactive_member_is_forbidden():
    with pytest.raises(HTTPException) as exc:
        resolve_membership(FakeDB({"role": "admin", "status": "suspended"}), uuid4(), uuid4())
    assert exc.value.status_code == 403
