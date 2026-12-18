# Permission register · 17 December 2026
**Decision: synthetic only.** No real corpus, credentials or collection authorization supplied. No collection performed.

| Source | Evidence and disposition |
|---|---|
| ProductPulse fictional scenario v1 | Internal testing approved. [Manifest](../data/manifests/quick_commerce_v1.json) governs both fictional products from one generator. Project maintainer owns attribution and removal. Regenerate or remove CSV, labels and manifest together. No external processing. |
| Owner CSV / volunteer | Pending ownership or informed consent, scope, redaction review and withdrawal procedure. |
| [Google Play](https://developers.google.com/android-publisher/reply-to-reviews) | Requires app-specific authority and review permissions. No grant recorded. |
| [Apple](https://developer.apple.com/app-store/ratings-and-reviews/) | App Store Connect roles govern review access. No organizational grant recorded. |
| [Academic lead](https://github.com/sealuzh/user_quality) | Upstream collection, redistribution and training rights unresolved. Blocked. |
| Public listings | Scraping excluded. No bulk rights assumed. |

## Copy per proposed source
Keep sensitive documentation and contacts outside Git. Reference a private record by opaque ID. Each pending use defaults to false.

```yaml
status: blocked
provider: null
product_service_and_channel: null
territory_basis: null
coverage_utc: null
sampling_method: null
source_url: null
terms_version_and_date: null
permission_contact_ref: null
upstream_authority_ref: null
allowed_uses: {analyze: false, train: false, external_processing: false, display: false, export: false}
personal_data_review: pending
retention_days: null
attribution: null
deletion_and_backup_expiry: null
reviewer_and_date: null
checksum_sha256: null
```

Before access, verify upstream authority, applicable privacy obligations, duration and each intended use per §6.1. After approval record actual collection time, content hash and the frozen permission snapshot. Recheck on terms changes. Never pool real and synthetic reporting.

## M2 authored source

[Annotations v1](../data/manifests/annotations_v1.json) is a separate internal fictional source for training and evaluation. The project maintainer controls the examples and removal. No user data, external processing, collection date or geographic claim applies. Removal requires invalidating the baseline, reports and derived outputs together. MiniLM is a model dependency with separate upstream rights documented in the [model card](model_card.md).

## M4 source permissions

The bundled scenario manifest explicitly allows internal display and export. Register each fictional source with the corresponding rights and confirm the file at import. The decision API checks both the frozen source manifest and the current source. An absent permission is denied. No external processing is authorized. Existing imports keep their original permission snapshots. The [handoff](M4_HANDOFF.md) covers retention limits and how to exercise deletion.
