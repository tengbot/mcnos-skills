---
name: mcnos-create-skill
description: Create or update governed MCNOS marketing skills with portable Agent Skill instructions, MCNOS runtime metadata, typed contracts, approval gates, deterministic validators, and release-ready packages. Use when a user asks to create, scaffold, refactor, validate, package, or version an official mcnos-* skill for Codex or the MCNOS SaaS runtime.
---

# Create an MCNOS Skill

Create one skill for one clear top-level business task. Keep the portable Agent
Skill separate from the allow-listed SaaS handler.

## Workflow

1. Confirm concrete trigger examples, expected artifacts, stop conditions, host,
   permissions, approval gates, and visibility.
2. Read [authoring-contract.md](references/authoring-contract.md) before changing
   the skill folder.
3. Read [runtime-manifest.md](references/runtime-manifest.md) when the skill can
   run in MCNOS SaaS.
4. Run `scripts/create_mcnos_skill.py` for a new skill. Never hand-create the
   initial structure.
5. Replace generic instructions with the domain workflow. Keep `SKILL.md` below
   500 lines and link every conditional reference directly from it.
6. Add only deterministic local helpers to `scripts/`. Never place a SaaS
   handler, credential, customer data, browser profile, or live token in a skill.
7. Run `scripts/validate_mcnos_skill.py <skill-folder>` until it passes.
8. Read [release.md](references/release.md) before tagging or distributing.

## Required behavior

- Use English for source instructions, manifests, schemas, and fixture keys.
- Use `locale` and `market` fields for localized outputs.
- Separate execution status from result quality.
- Require explicit approval IDs for gated actions.
- Produce evidence references for factual claims.
- Treat `agents/mcnos.yaml` as declarative metadata, never executable authority.

## Stop conditions

Stop and report the exact gap when the requested handler is not allow-listed,
required schemas are unavailable, live credentials would enter the package, or a
publish-capable workflow lacks an approval gate.
