"""Tenant scoped synthetic ingestion."""

from alembic import op

revision = "m1"
down_revision = None

tables = {
    "products": "name text NOT NULL, vertical text NOT NULL, unique(workspace_id,name)",
    "sources": """product_id uuid NOT NULL, provider text NOT NULL, permission_manifest jsonb NOT NULL,
foreign key(workspace_id,product_id) references products(workspace_id,id),
unique(workspace_id,product_id,provider)""",
    "previews": """actor uuid NOT NULL, checksum text NOT NULL, mapping jsonb NOT NULL, rows jsonb NOT NULL,
errors jsonb NOT NULL, expires_at timestamptz NOT NULL, job_id uuid""",
    "datasets": """checksum text NOT NULL, kind text NOT NULL DEFAULT 'synthetic' CHECK(kind='synthetic'),
mapping jsonb NOT NULL, permission_snapshot jsonb NOT NULL, actor uuid NOT NULL,
unique(workspace_id,checksum)""",
    "jobs": """dataset_id uuid NOT NULL UNIQUE, state text NOT NULL default 'queued'
CHECK(state IN ('queued','running','failed','succeeded','partial')), attempt int default 0 NOT NULL,
available_at timestamptz default now(), lease_until timestamptz, heartbeat_at timestamptz, error_code text,
foreign key(workspace_id,dataset_id) references datasets(workspace_id,id)""",
    "import_jobs": """job_id uuid NOT NULL UNIQUE, seen int NOT NULL, inserted int default 0, updated int default 0,
duplicates int default 0, rejected int NOT NULL, errors jsonb NOT NULL,
foreign key(workspace_id,job_id) references jobs(workspace_id,id),
check(inserted+updated+duplicates+rejected<=seen)""",
    "staging": """job_id uuid NOT NULL, row_number int NOT NULL, payload jsonb NOT NULL,
foreign key(workspace_id,job_id) references jobs(workspace_id,id), unique(job_id,row_number)""",
    "feedback": """source_id uuid NOT NULL, external_id text, fingerprint text NOT NULL, revision int NOT NULL,
body jsonb NOT NULL, foreign key(workspace_id,source_id) references sources(workspace_id,id),
unique(workspace_id,source_id,fingerprint)""",
    "feedback_revisions": """feedback_id uuid NOT NULL, revision int NOT NULL, body jsonb NOT NULL,
foreign key(workspace_id,feedback_id) references feedback(workspace_id,id),unique(feedback_id,revision)""",
    "feedback_dataset": """dataset_id uuid NOT NULL, feedback_id uuid NOT NULL, row_number int NOT NULL,
foreign key(workspace_id,dataset_id) references datasets(workspace_id,id),
foreign key(workspace_id,feedback_id) references feedback(workspace_id,id), unique(dataset_id,feedback_id)""",
}


def upgrade():
    op.execute("""
    CREATE EXTENSION IF NOT EXISTS vector;
    CREATE TABLE users(id uuid PRIMARY KEY, auth_subject text UNIQUE NOT NULL);
    CREATE TABLE workspaces(id uuid PRIMARY KEY, name text NOT NULL, owner_id uuid REFERENCES users NOT NULL,
        timezone text DEFAULT 'Asia/Kolkata',created_at timestamptz DEFAULT now(),updated_at timestamptz DEFAULT now());
    CREATE TABLE memberships(workspace_id uuid REFERENCES workspaces,user_id uuid REFERENCES users,
        role text CHECK(role IN ('owner','viewer')), PRIMARY KEY(workspace_id,user_id));
    ALTER TABLE users ENABLE ROW LEVEL SECURITY;
    ALTER TABLE workspaces ENABLE ROW LEVEL SECURITY;
    ALTER TABLE memberships ENABLE ROW LEVEL SECURITY;
    CREATE FUNCTION actor() RETURNS uuid LANGUAGE sql STABLE AS
    $$ SELECT nullif(current_setting('pulse.actor',true),'')::uuid $$;
    CREATE FUNCTION tenant() RETURNS uuid LANGUAGE sql STABLE AS
    $$ SELECT nullif(current_setting('pulse.workspace',true),'')::uuid $$;
    CREATE POLICY self ON users TO pulse_api USING (id=actor());
    CREATE POLICY self ON memberships FOR SELECT TO pulse_api USING (user_id=actor());
    CREATE POLICY join_owner ON memberships FOR INSERT TO pulse_api
        WITH CHECK(user_id=actor() AND role='owner' AND EXISTS
        (SELECT FROM workspaces WHERE id=workspace_id AND owner_id=actor()));
    CREATE POLICY member ON workspaces TO pulse_api USING (owner_id=actor() OR EXISTS
        (SELECT FROM memberships m WHERE m.workspace_id=workspaces.id AND m.user_id=actor()))
        WITH CHECK(owner_id=actor());
    GRANT SELECT,INSERT ON users,workspaces,memberships TO pulse_api;
    """)
    for name, fields in tables.items():
        op.execute(f"""CREATE TABLE {name}(
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),workspace_id uuid NOT NULL REFERENCES workspaces,
        created_at timestamptz DEFAULT now(),updated_at timestamptz DEFAULT now(),
        unique(workspace_id,id),{fields});
        ALTER TABLE {name} ENABLE ROW LEVEL SECURITY;
        CREATE POLICY member ON {name} TO pulse_api USING
        (workspace_id=tenant() AND EXISTS(SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()))
        WITH CHECK(workspace_id=tenant() AND EXISTS(SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor() AND role='owner'));
        CREATE POLICY scoped ON {name} TO pulse_worker USING(workspace_id=tenant());
        """)
    op.execute("""
    CREATE INDEX queue ON jobs(state,available_at);
    CREATE UNIQUE INDEX source_identity ON feedback(workspace_id,source_id,external_id) WHERE external_id IS NOT NULL;
    GRANT SELECT,INSERT ON products,sources,previews,datasets,jobs,import_jobs,staging TO pulse_api;
    GRANT UPDATE ON previews,jobs TO pulse_api;
    GRANT SELECT ON products,sources,datasets TO pulse_worker;
    GRANT SELECT,UPDATE ON jobs,import_jobs TO pulse_worker;
    GRANT SELECT,DELETE ON staging TO pulse_worker;
    GRANT SELECT,INSERT ON feedback,feedback_revisions,feedback_dataset TO pulse_worker;
    GRANT UPDATE ON feedback TO pulse_worker;
    CREATE FUNCTION claim_import() RETURNS TABLE(wid uuid,jid uuid,fence int)
    LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog,public AS $$
    BEGIN
        DELETE FROM public.previews WHERE expires_at<=now();
        UPDATE public.jobs SET state='failed',error_code='lease_expired'
          WHERE state='running' AND lease_until<now() AND attempt>=3;
        RETURN QUERY
        UPDATE public.jobs SET state='running',attempt=attempt+1,heartbeat_at=now(),
          lease_until=now()+interval '60 seconds',updated_at=now(),error_code=null
        WHERE id=(SELECT id FROM public.jobs
          WHERE (state='queued' AND available_at<=now()) OR (state='running' AND lease_until<now())
          ORDER BY available_at,id FOR UPDATE SKIP LOCKED LIMIT 1)
        RETURNING workspace_id,id,attempt;
    END $$;
    REVOKE ALL ON FUNCTION claim_import() FROM PUBLIC;
    GRANT EXECUTE ON FUNCTION claim_import() TO pulse_worker;
    """)


def downgrade():
    op.execute("DROP FUNCTION claim_import()")
    for name in reversed(tables):
        op.execute(f"DROP TABLE {name}")
    op.execute(
        "DROP TABLE memberships,workspaces,users; DROP FUNCTION actor(),tenant()"
    )
