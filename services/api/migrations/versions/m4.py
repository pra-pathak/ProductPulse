"""Decision history, evidence constraints and transactional purge queue."""

from alembic import op

revision = "m4"
down_revision = "m3_counts"

tables = {
    "opportunities": """snapshot_id uuid NOT NULL, revision integer NOT NULL DEFAULT 1,
state_json jsonb NOT NULL, owner_id uuid NOT NULL DEFAULT actor(), editor_id uuid NOT NULL DEFAULT actor(),
UNIQUE(workspace_id,id,snapshot_id),
FOREIGN KEY(workspace_id,snapshot_id) REFERENCES snapshots(workspace_id,id)""",
    "opportunity_versions": """opportunity_id uuid NOT NULL, revision int NOT NULL, state_json jsonb NOT NULL,
editor_id uuid NOT NULL DEFAULT actor(), UNIQUE(opportunity_id,revision),
FOREIGN KEY(workspace_id,opportunity_id) REFERENCES opportunities(workspace_id,id)""",
    "evidence_links": """opportunity_id uuid NOT NULL,snapshot_id uuid NOT NULL,feedback_revision_id uuid,metric_result_id uuid,
note text NOT NULL, origin text NOT NULL DEFAULT 'manual',
CHECK(num_nonnulls(feedback_revision_id,metric_result_id)=1),
UNIQUE NULLS NOT DISTINCT(opportunity_id,feedback_revision_id,metric_result_id),
FOREIGN KEY(workspace_id,opportunity_id,snapshot_id) REFERENCES opportunities(workspace_id,id,snapshot_id),
FOREIGN KEY(workspace_id,snapshot_id,feedback_revision_id) REFERENCES snapshot_members(workspace_id,snapshot_id,revision_id),
FOREIGN KEY(workspace_id,snapshot_id,metric_result_id) REFERENCES metric_results(workspace_id,snapshot_id,id)""",
    "audit_events": """actor_id uuid NOT NULL DEFAULT actor(), action text NOT NULL, target_type text NOT NULL,target_id uuid NOT NULL""",
    "purge_jobs": """actor_id uuid NOT NULL DEFAULT actor(),dataset_id uuid,state text NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','removed','failed'))""",
}


def upgrade():
    op.execute("""
    ALTER TABLE snapshot_members ADD CONSTRAINT m4_member UNIQUE(workspace_id,snapshot_id,revision_id);
    ALTER TABLE metric_results ADD CONSTRAINT m4_metric UNIQUE(workspace_id,snapshot_id,id);
    """)
    for name, fields in tables.items():
        op.execute(f"""CREATE TABLE {name}(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        workspace_id uuid NOT NULL,created_at timestamptz NOT NULL DEFAULT now(),updated_at timestamptz NOT NULL DEFAULT now(),
        unique(workspace_id,id),{fields});
        ALTER TABLE {name} ENABLE ROW LEVEL SECURITY;
        CREATE POLICY owner ON {name} TO pulse_api USING(workspace_id=tenant() AND EXISTS
        (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor() AND role='owner'));
        GRANT SELECT,INSERT ON {name} TO pulse_api;""")
        if name != "purge_jobs":
            op.execute(f"""CREATE POLICY reader ON {name} FOR SELECT TO pulse_api USING(workspace_id=tenant()
            AND EXISTS(SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()));""")
    op.execute("""
    GRANT UPDATE ON opportunities TO pulse_api;
    GRANT DELETE ON evidence_links TO pulse_api;
    CREATE POLICY receipt ON purge_jobs FOR SELECT TO pulse_api USING(actor_id=actor());
    CREATE UNIQUE INDEX pending ON purge_jobs(workspace_id) WHERE state='queued';
    CREATE FUNCTION purge_next() RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER
    SET search_path=pg_catalog,public AS $$
    DECLARE j purge_jobs; w uuid; d uuid; runs uuid[]; snaps uuid[]; imports uuid[]; affected uuid[];
    BEGIN
      SELECT * INTO j FROM purge_jobs WHERE state='queued' ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED;
      IF NOT FOUND THEN RETURN false; END IF;
      w:=j.workspace_id; d:=j.dataset_id;
      PERFORM pg_advisory_xact_lock(hashtextextended(w::text,4));
      BEGIN
        IF NOT EXISTS(SELECT FROM memberships WHERE workspace_id=w AND user_id=j.actor_id AND role='owner')
        OR (d IS NOT NULL AND NOT EXISTS(SELECT FROM datasets WHERE workspace_id=w AND id=d))
        THEN RAISE EXCEPTION 'scope unavailable'; END IF;
        PERFORM id FROM jobs WHERE workspace_id=w FOR UPDATE;
        PERFORM id FROM model_runs WHERE workspace_id=w FOR UPDATE;
        imports:=ARRAY(SELECT id FROM jobs WHERE workspace_id=w AND (d IS NULL OR dataset_id=d));
        runs:=ARRAY(SELECT id FROM model_runs WHERE workspace_id=w AND (d IS NULL OR dataset_id=d));
        snaps:=ARRAY(SELECT id FROM snapshots WHERE workspace_id=w AND run_id=ANY(runs));
        DELETE FROM evidence_links WHERE workspace_id=w AND snapshot_id=ANY(snaps);
        DELETE FROM opportunity_versions WHERE workspace_id=w AND opportunity_id IN
          (SELECT id FROM opportunities WHERE workspace_id=w AND snapshot_id=ANY(snaps));
        DELETE FROM opportunities WHERE workspace_id=w AND snapshot_id=ANY(snaps);
        DELETE FROM metric_results WHERE workspace_id=w AND snapshot_id=ANY(snaps);
        DELETE FROM taxonomy_drafts WHERE workspace_id=w AND snapshot_id=ANY(snaps);
        DELETE FROM snapshot_members WHERE workspace_id=w AND snapshot_id=ANY(snaps);
        DELETE FROM snapshots WHERE workspace_id=w AND id=ANY(snaps);
        DELETE FROM cluster_members WHERE workspace_id=w AND model_run_id=ANY(runs);
        DELETE FROM topic_assignments WHERE workspace_id=w AND model_run_id=ANY(runs);
        DELETE FROM embeddings WHERE workspace_id=w AND model_run_id=ANY(runs);
        DELETE FROM predictions WHERE workspace_id=w AND model_run_id=ANY(runs);
        DELETE FROM model_runs WHERE workspace_id=w AND id=ANY(runs);
        DELETE FROM staging WHERE workspace_id=w AND job_id=ANY(imports);
        DELETE FROM import_jobs WHERE workspace_id=w AND job_id=ANY(imports);
        DELETE FROM previews WHERE workspace_id=w AND (d IS NULL OR job_id=ANY(imports)
          OR checksum IN (SELECT checksum FROM datasets WHERE workspace_id=w AND id=d));
        DELETE FROM jobs WHERE workspace_id=w AND id=ANY(imports);
        affected:=ARRAY(SELECT feedback_id FROM feedback_dataset WHERE workspace_id=w AND (d IS NULL OR dataset_id=d));
        DELETE FROM feedback_dataset WHERE workspace_id=w AND (d IS NULL OR dataset_id=d);
        DELETE FROM feedback_revisions r WHERE workspace_id=w AND (d IS NULL OR feedback_id=ANY(affected))
          AND NOT EXISTS(SELECT FROM feedback_dataset f WHERE f.workspace_id=w AND
          (f.revision_id=r.id OR (f.revision_id IS NULL AND f.feedback_id=r.feedback_id)));
        DELETE FROM feedback f WHERE workspace_id=w AND (d IS NULL OR id=ANY(affected))
          AND NOT EXISTS(SELECT FROM feedback_dataset x WHERE x.workspace_id=w AND x.feedback_id=f.id);
        UPDATE feedback f SET revision=r.revision,body=r.body,updated_at=now()
          FROM (SELECT DISTINCT ON(feedback_id) * FROM feedback_revisions WHERE workspace_id=w
          AND feedback_id=ANY(affected) ORDER BY feedback_id,revision DESC) r
          WHERE f.workspace_id=w AND f.id=r.feedback_id AND f.revision<>r.revision;
        DELETE FROM datasets WHERE workspace_id=w AND (d IS NULL OR id=d);
        IF d IS NULL THEN
          DELETE FROM sources WHERE workspace_id=w;
          DELETE FROM products WHERE workspace_id=w;
          DELETE FROM memberships WHERE workspace_id=w;
          DELETE FROM workspaces WHERE id=w;
        END IF;
        UPDATE purge_jobs SET state='removed',updated_at=clock_timestamp() WHERE id=j.id;
      EXCEPTION WHEN OTHERS THEN
        UPDATE purge_jobs SET state='failed',updated_at=clock_timestamp() WHERE id=j.id;
      END;
      INSERT INTO audit_events(workspace_id,actor_id,action,target_type,target_id)
        SELECT w,j.actor_id,state,'purge',id FROM purge_jobs WHERE id=j.id;
      RETURN true;
    END $$;
    REVOKE ALL ON FUNCTION purge_next() FROM PUBLIC;
    GRANT EXECUTE ON FUNCTION purge_next() TO pulse_worker;
    """)


def downgrade():
    op.execute("""DROP FUNCTION purge_next();
    DROP TABLE evidence_links,opportunity_versions,opportunities,audit_events,purge_jobs;
    ALTER TABLE snapshot_members DROP CONSTRAINT m4_member;
    ALTER TABLE metric_results DROP CONSTRAINT m4_metric;""")
