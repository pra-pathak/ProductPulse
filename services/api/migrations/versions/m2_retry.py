"""Allow owners to request a new run while retaining the failed run."""

from alembic import op

revision = "m2_retry"
down_revision = "m2"


def upgrade():
    op.execute("""
    CREATE UNIQUE INDEX one_active_analysis ON model_runs(workspace_id,dataset_id)
        WHERE state IN ('queued','running');
    CREATE POLICY request_run ON model_runs FOR INSERT TO pulse_api WITH CHECK (
        workspace_id=tenant() AND EXISTS(SELECT FROM memberships WHERE workspace_id=tenant()
        AND user_id=actor() AND role='owner'));
    GRANT INSERT(workspace_id,dataset_id) ON model_runs TO pulse_api;
    """)


def downgrade():
    op.execute("""
    REVOKE INSERT(workspace_id,dataset_id) ON model_runs FROM pulse_api;
    DROP POLICY request_run ON model_runs;
    DROP INDEX one_active_analysis;
    """)
