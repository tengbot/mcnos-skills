# MCNOS Runtime Manifest

`agents/mcnos.yaml` declares how a portable skill maps to a controlled runtime.
It does not grant execution authority by itself.

Required fields:

- `schema_version`: manifest contract version, currently `"1"`.
- `skill_id`: exact folder and frontmatter name.
- `version`: immutable semantic version.
- `handler`: allow-list key for a compiled TypeScript handler.
- `input_schema` and `output_schema`: stable schema identifiers.
- `permissions`: least-privilege `resource:action` scopes.
- `execution.hosts`: `codex`, `mcnos-saas`, or both.
- `execution.cost_class`, `max_runtime_seconds`, and `retries`.
- `approvals`: required named gates.
- `visibility`: `public`, `private`, or `official`.
- `release_channel`: `stable`, `beta`, or `internal`.

SaaS ingestion must reject unknown handlers, unknown permissions, mutable
versions, checksum mismatches, and packages containing secrets. A publish handler
must verify the persisted approval ID and idempotency key at execution time.
