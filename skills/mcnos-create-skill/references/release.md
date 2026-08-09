# Release Contract

1. Run the original Agent Skill validator and the MCNOS validator.
2. Run repository tests and contract fixtures.
3. Create the deterministic ZIP package and `.sha256` sidecar.
4. Review the package file list for credentials and customer data.
5. Tag the exact commit with the manifest SemVer.
6. Let CI rebuild the package and compare the checksum.
7. Register the immutable version; never replace an existing version in place.

Use a new patch version for instruction or fixture fixes, a minor version for
backward-compatible behavior, and a major version for contract-breaking changes.
