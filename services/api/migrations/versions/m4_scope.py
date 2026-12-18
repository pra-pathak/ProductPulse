"""Inspect only membership keys for ambiguous legacy purges."""

from alembic import op

revision = "m4_scope"
down_revision = "m4"


def upgrade():
    op.execute("""
    GRANT SELECT(workspace_id,dataset_id,feedback_id,revision_id) ON feedback_dataset TO pulse_api;
    CREATE INDEX surviving_revision ON feedback_dataset(workspace_id,revision_id);
    CREATE INDEX surviving_feedback ON feedback_dataset(workspace_id,feedback_id);
    CREATE INDEX brief_snapshot ON opportunities(workspace_id,snapshot_id,updated_at);
    REVOKE INSERT ON purge_jobs,audit_events FROM pulse_api;
    GRANT INSERT(workspace_id,dataset_id) ON purge_jobs TO pulse_api;
    GRANT INSERT(workspace_id,action,target_type,target_id) ON audit_events TO pulse_api;
    """)


def downgrade():
    op.execute("""
    REVOKE SELECT(workspace_id,dataset_id,feedback_id,revision_id) ON feedback_dataset FROM pulse_api;
    DROP INDEX surviving_revision,surviving_feedback,brief_snapshot;
    GRANT INSERT ON purge_jobs,audit_events TO pulse_api;
    """)
