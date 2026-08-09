# MCNOS Skill Authoring Contract

## Contents

- Naming and triggers
- Folder contract
- Instruction design
- Security boundary
- Completion checklist

## Naming and triggers

Use a lowercase, hyphenated, verb-led name beginning with `mcnos-`. Keep it at
64 characters or fewer. Put every trigger condition in the frontmatter
`description`; the body is loaded only after triggering.

## Folder contract

Require `SKILL.md`, `agents/openai.yaml`, `agents/mcnos.yaml`, `references/`,
`scripts/`, and `assets/`. Keep reference files directly inside `references/`.
Do not add a README, changelog, installation guide, or nested reference tree to
an individual skill.

## Instruction design

Write imperative instructions. Keep the main decision path in `SKILL.md` and
move channel rules, schemas, examples, and policy details into direct references.
Define typed input, typed output, stopping conditions, evidence requirements,
approval gates, and failure behavior. One skill should represent one user-visible
business task, not a universal agent and not a microscopic helper.

## Security boundary

Skill scripts are optional deterministic helpers for a local agent. MCNOS SaaS
never executes them. SaaS maps the manifest `handler` to a compiled, reviewed,
allow-listed TypeScript implementation. Do not store credentials, cookies,
browser profiles, private keys, production identifiers, or real customer data.

## Completion checklist

- The frontmatter contains only `name` and `description`.
- `agents/openai.yaml` mentions `$skill-name` in `default_prompt`.
- `agents/mcnos.yaml` uses an immutable SemVer and least-privilege scopes.
- Publish permission has a final-content approval gate.
- Every factual artifact supports evidence references.
- Validation, fixture tests, and deterministic packaging pass.
