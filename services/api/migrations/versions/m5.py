"""Append-only owner actions, scoped retrieval and automatic purge."""

from alembic import op

revision = "m5"
down_revision = "m4_scope"


def upgrade():
    op.execute("""
    GRANT SELECT(workspace_id,model_run_id,feedback_revision_id,embedding) ON embeddings TO pulse_api;
    CREATE TABLE roadmap_items(
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),workspace_id uuid NOT NULL,opportunity_id uuid NOT NULL,
      editor_id uuid NOT NULL DEFAULT actor(),created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
      revision integer NOT NULL CHECK(revision>0),bucket text NOT NULL CHECK(bucket IN ('Now','Next','Later','Not planned')),
      hypothesis text NOT NULL,outcome text NOT NULL,success_metric text NOT NULL,review_date date NOT NULL,
      UNIQUE(workspace_id,opportunity_id,revision),
      FOREIGN KEY(workspace_id,opportunity_id) REFERENCES opportunities(workspace_id,id) ON DELETE CASCADE);
    CREATE TABLE alert_reviews(
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),workspace_id uuid NOT NULL,snapshot_id uuid NOT NULL,
      editor_id uuid NOT NULL DEFAULT actor(),created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
      topic text NOT NULL,detector text NOT NULL,week date NOT NULL,
      verdict text NOT NULL CHECK(verdict IN ('confirmed','dismissed')),
      FOREIGN KEY(workspace_id,snapshot_id) REFERENCES snapshots(workspace_id,id) ON DELETE CASCADE);
    CREATE INDEX reviewed_week ON alert_reviews(workspace_id,snapshot_id,topic,week);
    """)
    for table in ("roadmap_items", "alert_reviews"):
        op.execute(f"""ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
        CREATE POLICY member ON {table} TO pulse_api USING(workspace_id=tenant() AND EXISTS
         (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()))
         WITH CHECK(workspace_id=tenant() AND editor_id=actor() AND EXISTS
         (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor() AND role='owner'));
        GRANT SELECT,INSERT ON {table} TO pulse_api;""")


def downgrade():
    op.execute("""DROP TABLE roadmap_items,alert_reviews;
    REVOKE SELECT(workspace_id,model_run_id,feedback_revision_id,embedding) ON embeddings FROM pulse_api;""")
