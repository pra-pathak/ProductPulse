"""Materialize source counts at publication, never from a mutable latest view."""

from alembic import op

revision = "m3_counts"
down_revision = "m3"


def upgrade():
    op.execute("""
        CREATE TABLE metric_results(
          id uuid PRIMARY KEY DEFAULT gen_random_uuid(), workspace_id uuid NOT NULL REFERENCES workspaces,
          snapshot_id uuid NOT NULL, metric_key text NOT NULL, topic text,
          numerator bigint NOT NULL, denominator bigint NOT NULL,
          value numeric GENERATED ALWAYS AS (numerator::numeric/nullif(denominator,0)) STORED,
          methodology_version text NOT NULL DEFAULT 'review-v1',
          created_at timestamptz DEFAULT now(), updated_at timestamptz DEFAULT now(),
          CHECK(numerator>=0 AND denominator>=numerator), UNIQUE(workspace_id,id),
          UNIQUE NULLS NOT DISTINCT (workspace_id,snapshot_id,metric_key,topic),
          FOREIGN KEY(workspace_id,snapshot_id) REFERENCES snapshots(workspace_id,id));
        ALTER TABLE metric_results ENABLE ROW LEVEL SECURITY;
        CREATE POLICY member ON metric_results TO pulse_api USING(workspace_id=tenant() AND EXISTS
          (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor()))
          WITH CHECK(workspace_id=tenant() AND EXISTS
          (SELECT FROM memberships WHERE workspace_id=tenant() AND user_id=actor() AND role='owner'));
        CREATE POLICY worker_scope ON metric_results TO pulse_worker USING(workspace_id=tenant());
        GRANT SELECT,INSERT ON metric_results TO pulse_api,pulse_worker;
        CREATE FUNCTION snapshot_counts(w uuid,sid uuid) RETURNS void
        LANGUAGE sql SET search_path=pg_catalog,public AS $$
          WITH cohort AS MATERIALIZED (
              SELECT feedback_id,topics,sentiment FROM snapshot_members WHERE workspace_id=w AND snapshot_id=sid
          ), totals AS (
              SELECT count(*) n,count(*) filter(where sentiment='negative') neg,
                  count(*) filter(where sentiment<>'unknown') known FROM cohort
          ), mentions AS (
              SELECT k,count(distinct feedback_id) hits FROM cohort,unnest(topics) k GROUP BY k
          )
          INSERT INTO metric_results(workspace_id,snapshot_id,metric_key,topic,numerator,denominator)
          SELECT w,sid,'negative_share',null,neg,known FROM totals
          UNION ALL SELECT w,sid,'coverage',null,n,n FROM totals
          UNION ALL SELECT w,sid,'prevalence',key,coalesce(hits,0),n FROM totals
              CROSS JOIN snapshots s CROSS JOIN LATERAL jsonb_object_keys(s.labels) key
              LEFT JOIN mentions ON mentions.k=key
              WHERE s.workspace_id=w AND s.id=sid
        $$;
        REVOKE ALL ON FUNCTION snapshot_counts(uuid,uuid) FROM PUBLIC;
        GRANT EXECUTE ON FUNCTION snapshot_counts(uuid,uuid) TO pulse_api,pulse_worker;
        CREATE FUNCTION publish_counts() RETURNS trigger LANGUAGE plpgsql SET search_path=pg_catalog,public AS $$
        BEGIN
          PERFORM snapshot_counts(workspace_id,snapshot_id) FROM
            (SELECT DISTINCT workspace_id,snapshot_id FROM added_rows) changed;
          RETURN NULL;
        END $$;
        CREATE TRIGGER publish_metrics AFTER INSERT ON snapshot_members REFERENCING NEW TABLE AS added_rows
          FOR EACH STATEMENT EXECUTE FUNCTION publish_counts();
        SELECT snapshot_counts(workspace_id,id) FROM snapshots;
    """)


def downgrade():
    op.execute("""
        DROP TRIGGER publish_metrics ON snapshot_members;
        DROP FUNCTION publish_counts(),snapshot_counts(uuid,uuid);
        DROP TABLE metric_results;
    """)
