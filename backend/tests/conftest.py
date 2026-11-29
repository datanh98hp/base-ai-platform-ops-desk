import os
os.environ.setdefault("JWT_SECRET", "local-test-secret-that-is-long-enough-32")
os.environ.setdefault("JWT_ISSUER", "ai-ops-desk")
os.environ.setdefault("JWT_AUDIENCE", "ai-ops-desk-api")
