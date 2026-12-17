# ProductPulse development
Read docs/PRODUCTPULSE_MASTER_PLAN.md in full before changes. It governs scope. Check git status, docs/checkpoint.md and docs/adr first. Work one authorized milestone at a time. Stop at its verification gate. Record commands, failures, decisions and deviations. Ask before changing material decisions or spending money.

Use fictional data only until rights are recorded and approved per source. Never scrape, mix real and synthetic results, commit private inputs, expose secrets, log raw text, or send feedback to providers by default. No invented integrations, interviews, results or quality claims.

Preserve tenant boundaries on every ID, job, cache and query. Use scoped repositories and RLS for future tenant tables. Version evidence and invalidate on deletion. Compute metrics deterministically. Keep human decisions explicit. No production notebook dependency.

Run make test and make smoke after setup. Verify seed regeneration without editing expected outputs to hide changes. Update the checkpoint and changelog before advancing.
