"""Pin input revisions and isolate model outputs from import completion."""

from alembic import op

revision = "m2"
down_revision = "m1"

relations = {
    "model_runs": """dataset_id uuid NOT NULL, state text NOT NULL DEFAULT 'queued' CHECK (state IN ('queued','running','ready','failed')),
config jsonb NOT NULL DEFAULT '{}',artifact_hash text, error_code text, started_at timestamptz, ended_at timestamptz,
lease_until timestamptz, attempt integer NOT NULL DEFAULT 0, processed int DEFAULT 0, unknown_count int DEFAULT 0,
FOREIGN KEY(workspace_id,dataset_id) REFERENCES datasets(workspace_id,id)""",
    "predictions": """task text NOT NULL,label text NOT NULL, unique(model_run_id,feedback_revision_id,task,label)""",
    "embeddings": """embedding vector(384) NOT NULL,input_hash text NOT NULL,unique(model_run_id,feedback_revision_id)""",
    "topic_assignments": """taxonomy_version text NOT NULL,topic text NOT NULL,origin text NOT NULL,
unique(model_run_id,feedback_revision_id,topic)""",
    "cluster_members": """cluster_id int NOT NULL,unique(model_run_id,feedback_revision_id)""",
}


def upgrade():
    op.execute("""
    ALTER TABLE feedback_dataset ADD COLUMN revision_id uuid,
        ADD FOREIGN KEY(workspace_id,revision_id) REFERENCES feedback_revisions(workspace_id,id);
    GRANT UPDATE(revision_id) ON feedback_dataset TO pulse_worker;
    """)
    for name, fields in relations.items():
        if name != "model_runs":
            fields = (
                """model_run_id uuid NOT NULL,feedback_revision_id uuid NOT NULL,
                FOREIGN KEY(workspace_id,model_run_id) REFERENCES model_runs(workspace_id,id),
                FOREIGN KEY(workspace_id,feedback_revision_id) REFERENCES feedback_revisions(workspace_id,id),"""
                + fields
            )
        op.execute(f"""CREATE TABLE {name}(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
            workspace_id uuid NOT NULL REFERENCES workspaces,created_at timestamptz DEFAULT now(),
            updated_at timestamptz DEFAULT now(),unique(workspace_id,id),{fields});
            ALTER TABLE {name} ENABLE ROW LEVEL SECURITY;
            CREATE POLICY scoped ON {name} TO pulse_worker USING(workspace_id=tenant());
            CREATE POLICY member ON {name} FOR SELECT TO pulse_api USING(workspace_id=tenant()
                AND EXISTS(SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()));
            GRANT SELECT,INSERT ON {name} TO pulse_worker;
            """)
    op.execute("""
        GRANT UPDATE ON model_runs TO pulse_worker;
        GRANT SELECT ON model_runs TO pulse_api;
        CREATE INDEX pending_models ON model_runs(state,created_at);
        CREATE INDEX dataset_runs ON model_runs(workspace_id,dataset_id,created_at);
        CREATE FUNCTION claim_model() RETURNS TABLE(wid uuid,rid uuid,fence int)
        LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
        BEGIN
            UPDATE public.model_runs SET state='failed',error_code='lease_expired',ended_at=now()
              WHERE state='running' AND lease_until<now() AND attempt>=3;
            RETURN QUERY UPDATE public.model_runs SET state='running',attempt=attempt+1,
              started_at=now(),lease_until=now()+interval '5 minutes',updated_at=now()
              WHERE id=(SELECT id FROM public.model_runs WHERE state='queued'
                OR (state='running' AND lease_until<now()) ORDER BY created_at,id FOR UPDATE SKIP LOCKED LIMIT 1)
              RETURNING workspace_id,id,attempt;
        END $$;
        REVOKE ALL ON FUNCTION claim_model() FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION claim_model() TO pulse_worker;
    """)


def downgrade():
    op.execute("DROP FUNCTION claim_model()")
    for name in reversed(relations):
        op.execute(f"DROP TABLE {name}")
    op.execute("ALTER TABLE feedback_dataset DROP COLUMN revision_id")
