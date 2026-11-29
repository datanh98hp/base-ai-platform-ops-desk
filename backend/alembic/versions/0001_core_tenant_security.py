"""Initial tenant, policy, tool registry and audit schema."""
from alembic import op
import sqlalchemy as sa

revision = "0001_core"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.create_table("organizations",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_table("users",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.String(320), nullable=False, unique=True),
        sa.Column("display_name", sa.String(160)),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_table("memberships",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(40), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "user_id", name="uq_membership_tenant_user"))
    op.create_table("policies",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("key", sa.String(100), nullable=False),
        sa.Column("effect", sa.String(8), nullable=False),
        sa.Column("resource", sa.String(160), nullable=False),
        sa.Column("action", sa.String(80), nullable=False),
        sa.Column("conditions", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "key", name="uq_policy_tenant_key"),
        sa.CheckConstraint("effect IN ('allow', 'deny')", name="ck_policy_effect"))
    op.create_table("tool_definitions",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("tool_key", sa.String(120), nullable=False),
        sa.Column("version", sa.String(32), nullable=False),
        sa.Column("input_schema", sa.JSON(), nullable=False),
        sa.Column("risk_level", sa.String(16), nullable=False),
        sa.Column("required_permission", sa.String(120), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("tenant_id", "tool_key", "version", name="uq_tool_tenant_key_version"),
        sa.CheckConstraint("risk_level IN ('low', 'medium', 'high', 'critical')", name="ck_tool_risk_level"))
    op.create_table("audit_events",
        sa.Column("id", sa.Uuid(), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", sa.Uuid(), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("event_type", sa.String(120), nullable=False),
        sa.Column("resource_type", sa.String(120)),
        sa.Column("resource_id", sa.String(160)),
        sa.Column("decision", sa.String(24)),
        sa.Column("correlation_id", sa.String(80)),
        sa.Column("metadata", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()))
    op.create_index("ix_memberships_user", "memberships", ["user_id"])
    op.create_index("ix_audit_tenant_created", "audit_events", ["tenant_id", "created_at"])
    op.create_index("ix_tools_tenant_enabled", "tool_definitions", ["tenant_id", "enabled"])

    # RLS applies even to table owners. API connects only as ops_runtime.
    for table in ("organizations", "users", "memberships", "policies", "tool_definitions", "audit_events"):
        op.execute(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY')
        op.execute(f'ALTER TABLE "{table}" FORCE ROW LEVEL SECURITY')
    tenant = "tenant_id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"
    user = "id = NULLIF(current_setting('app.user_id', true), '')::uuid"
    op.execute("CREATE POLICY tenant_isolation ON memberships USING (" + tenant +
               " AND user_id = NULLIF(current_setting('app.user_id', true), '')::uuid) WITH CHECK (" + tenant + ")")
    for table in ("policies", "tool_definitions", "audit_events"):
        op.execute(f'CREATE POLICY tenant_isolation ON "{table}" USING ({tenant}) WITH CHECK ({tenant})')
    org = "id = NULLIF(current_setting('app.tenant_id', true), '')::uuid"
    op.execute(f"CREATE POLICY tenant_isolation ON organizations USING ({org}) WITH CHECK ({org})")
    op.execute(f"CREATE POLICY self_access ON users USING ({user}) WITH CHECK ({user})")

    op.execute("GRANT USAGE ON SCHEMA public TO ops_runtime")
    op.execute("GRANT SELECT ON organizations, users, memberships TO ops_runtime")
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON policies, tool_definitions TO ops_runtime")
    op.execute("GRANT SELECT, INSERT ON audit_events TO ops_runtime")
    op.execute("REVOKE UPDATE, DELETE ON audit_events FROM ops_runtime")
    op.execute("GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ops_runtime")

def downgrade() -> None:
    for table, policy in (("audit_events", "tenant_isolation"), ("tool_definitions", "tenant_isolation"),
                          ("policies", "tenant_isolation"), ("memberships", "tenant_isolation"),
                          ("organizations", "tenant_isolation"), ("users", "self_access")):
        op.execute(f'DROP POLICY IF EXISTS {policy} ON "{table}"')
    for table in ("audit_events", "tool_definitions", "policies", "memberships", "users", "organizations"):
        op.drop_table(table)
