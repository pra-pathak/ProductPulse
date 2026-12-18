"""Immutable analysis cohorts. Old M1 datasets without pins are not reconstructed."""

from alembic import op

revision = "m3"
down_revision = "m2_retry"

TABLES = {
    "snapshots": """run_id uuid NOT NULL, parent_id uuid, version integer NOT NULL, labels jsonb NOT NULL,
    timezone text NOT NULL, filters jsonb NOT NULL DEFAULT '{}', action jsonb NOT NULL, editor uuid REFERENCES users,
    FOREIGN KEY(workspace_id,run_id) REFERENCES model_runs(workspace_id,id),
    FOREIGN KEY(workspace_id,parent_id) REFERENCES snapshots(workspace_id,id)""",
    "snapshot_members": """snapshot_id uuid NOT NULL, feedback_id uuid NOT NULL,revision_id uuid NOT NULL,
    product_id uuid NOT NULL, source_id uuid NOT NULL,row_number integer NOT NULL,
    day date,topics text[] NOT NULL, sentiment text NOT NULL,intents text[] NOT NULL,origin text NOT NULL, cluster_id int NOT NULL,
    UNIQUE(snapshot_id,feedback_id),UNIQUE(snapshot_id,revision_id),
    FOREIGN KEY(workspace_id,snapshot_id) REFERENCES snapshots(workspace_id,id),
    FOREIGN KEY(workspace_id,feedback_id) REFERENCES feedback(workspace_id,id),
    FOREIGN KEY(workspace_id,revision_id) REFERENCES feedback_revisions(workspace_id,id),
    FOREIGN KEY(workspace_id,product_id) REFERENCES products(workspace_id,id),
    FOREIGN KEY(workspace_id,source_id) REFERENCES sources(workspace_id,id)""",
    "taxonomy_drafts": """snapshot_id uuid NOT NULL, editor uuid NOT NULL REFERENCES users, change jsonb NOT NULL DEFAULT '{}',
    FOREIGN KEY(workspace_id,snapshot_id) REFERENCES snapshots(workspace_id,id)""",
}


def upgrade():
    for name, columns in TABLES.items():
        op.execute(f"""CREATE TABLE {name}(
        id uuid PRIMARY KEY DEFAULT gen_random_uuid(),workspace_id uuid NOT NULL REFERENCES workspaces,
        created_at timestamptz NOT NULL DEFAULT now(),updated_at timestamptz NOT NULL DEFAULT now(),
        UNIQUE(workspace_id,id),{columns});
        ALTER TABLE {name} ENABLE ROW LEVEL SECURITY;
        CREATE POLICY member ON {name} TO pulse_api USING(workspace_id=tenant() AND EXISTS
          (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()))
          WITH CHECK(workspace_id=tenant() AND EXISTS
          (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor() AND role='owner'));
        GRANT SELECT,INSERT ON {name} TO pulse_api;""")
    op.execute("""
    CREATE UNIQUE INDEX snapshot_line ON snapshots(workspace_id,run_id,version) WHERE filters='{}';
    CREATE INDEX cohort_date ON snapshot_members(workspace_id,snapshot_id,day,feedback_id);
    CREATE INDEX cohort_topics ON snapshot_members USING gin(topics);
    GRANT SELECT ON feedback_revisions TO pulse_api;
    GRANT UPDATE(change) ON taxonomy_drafts TO pulse_api;
    CREATE POLICY worker_scope ON workspaces FOR SELECT TO pulse_worker USING(id=tenant());
    GRANT SELECT(id,timezone) ON workspaces TO pulse_worker;
    CREATE POLICY worker_scope ON snapshots TO pulse_worker USING(workspace_id=tenant());
    CREATE POLICY worker_scope ON snapshot_members TO pulse_worker USING(workspace_id=tenant());
    GRANT INSERT,SELECT ON snapshots,snapshot_members TO pulse_worker;

    CREATE FUNCTION freeze_analysis(w uuid,run uuid) RETURNS void
    LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
    DECLARE sid uuid; zone text; expected int; n int;
    BEGIN
        SELECT timezone INTO STRICT zone FROM workspaces WHERE id=w;
        SELECT processed INTO STRICT expected FROM model_runs WHERE workspace_id=w AND id=run AND state='ready';
        INSERT INTO snapshots(workspace_id,run_id,version,timezone,action,labels)
        VALUES(w,run,1,zone,'{"type":"model"}',
        '{"delivery":"Delivery","support":"Support","refund":"Refund","offers":"Offers","freshness":"Freshness",
        "stock":"Stock","address":"Address","checkout":"Checkout","unknown":"Unassigned"}') RETURNING id INTO sid;
        WITH pred AS (
            SELECT feedback_revision_id AS rev,max(label) FILTER(WHERE task='sentiment') AS sentiment,
              array_agg(label ORDER BY label) FILTER(WHERE task='intent') AS intents
            FROM predictions WHERE workspace_id=w AND model_run_id=run GROUP BY feedback_revision_id
        ), tags AS (
            SELECT feedback_revision_id AS rev,array_agg(DISTINCT topic ORDER BY topic) AS topics,min(origin) AS origin
            FROM topic_assignments WHERE workspace_id=w AND model_run_id=run GROUP BY feedback_revision_id
        )
        INSERT INTO snapshot_members(workspace_id,snapshot_id,feedback_id,revision_id,product_id,source_id,
            row_number,day,topics,sentiment,intents,origin,cluster_id)
        SELECT w,sid,m.feedback_id,m.revision_id,s.product_id,s.id,m.row_number,
            ((r.body->>'published_at')::timestamptz AT TIME ZONE zone)::date,t.topics,p.sentiment,p.intents,t.origin,c.cluster_id
        FROM model_runs a JOIN feedback_dataset m ON m.workspace_id=w AND m.dataset_id=a.dataset_id
        JOIN feedback_revisions r ON r.workspace_id=w AND r.id=m.revision_id AND r.feedback_id=m.feedback_id
        JOIN feedback f ON f.workspace_id=w AND f.id=m.feedback_id
        JOIN sources s ON s.workspace_id=w AND s.id=f.source_id
        JOIN pred p ON p.rev=m.revision_id JOIN tags t ON t.rev=m.revision_id
        JOIN cluster_members c ON c.workspace_id=w AND c.model_run_id=run AND c.feedback_revision_id=m.revision_id
        WHERE a.workspace_id=w AND a.id=run;
        GET DIAGNOSTICS n=ROW_COUNT;
        IF n<>expected OR n=0 THEN RAISE EXCEPTION 'incomplete analysis'; END IF;
    END $$;
    REVOKE ALL ON FUNCTION freeze_analysis(uuid,uuid) FROM PUBLIC;
    GRANT EXECUTE ON FUNCTION freeze_analysis(uuid,uuid) TO pulse_worker;
    CREATE FUNCTION publish_analysis() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
    BEGIN PERFORM freeze_analysis(NEW.workspace_id,NEW.id); RETURN NEW; END $$;
    CREATE TRIGGER publish_run AFTER UPDATE OF state ON model_runs FOR EACH ROW
      WHEN (NEW.state='ready' AND OLD.state<>'ready') EXECUTE FUNCTION publish_analysis();
    SELECT freeze_analysis(workspace_id,id) FROM model_runs WHERE state='ready';
    """)


def downgrade():
    op.execute("""
    DROP TRIGGER publish_run ON model_runs;
    DROP FUNCTION publish_analysis(),freeze_analysis(uuid,uuid);
    DROP POLICY worker_scope ON workspaces;
    REVOKE SELECT(id,timezone) ON workspaces FROM pulse_worker;
    REVOKE SELECT ON feedback_revisions FROM pulse_api;
    DROP TABLE taxonomy_drafts,snapshot_members,snapshots;
    """)
