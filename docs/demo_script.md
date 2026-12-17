# Local M0 walkthrough
1. Run setup, migrate and seed-demo per the README. Inspect the scenario fields and checksums in data/manifests/quick_commerce_v1.json.
2. Compare syn-0100 in the fictional CSV and label sidecar. Two identical input rows share one label record.
3. Run make dev. Open the synthetic-only shell and the three probes from the README. A healthy worker indicates liveness only.
4. Stop with Ctrl+C and run make test. End here. Import, comparison and decision export require later gates.
