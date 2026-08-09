#!/usr/bin/env python3
"""Create a portable, governed MCNOS skill without host-specific paths."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


NAME_RE = re.compile(r"^mcnos-[a-z0-9]+(?:-[a-z0-9]+)*$")


def quoted(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--path", required=True, help="Parent directory for the skill")
    parser.add_argument("--description", required=True)
    parser.add_argument("--handler", required=True)
    parser.add_argument("--display-name")
    parser.add_argument("--short-description")
    parser.add_argument("--permission", action="append", default=[])
    parser.add_argument("--approval", action="append", default=[])
    parser.add_argument("--host", action="append", choices=["codex", "mcnos-saas"])
    parser.add_argument("--visibility", choices=["public", "private", "official"], default="official")
    parser.add_argument("--release-channel", choices=["stable", "beta", "internal"], default="internal")
    parser.add_argument("--version", default="0.1.0")
    return parser.parse_args()


def yaml_list(values: list[str], indent: int = 2) -> str:
    if not values:
        return " []"
    pad = " " * indent
    return "\n" + "\n".join(f"{pad}- {quoted(value)}" for value in values)


def create_skill(args: argparse.Namespace) -> Path:
    if not NAME_RE.fullmatch(args.name) or len(args.name) > 64:
        raise ValueError("name must start with mcnos-, use lowercase hyphen-case, and be <=64 characters")
    if not re.fullmatch(r"[a-z][a-z0-9.-]+", args.handler):
        raise ValueError("handler must be a lowercase allow-list key")
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?", args.version):
        raise ValueError("version must be SemVer")

    target = Path(args.path).expanduser().resolve() / args.name
    if target.exists():
        raise FileExistsError(f"skill already exists: {target}")
    for directory in ("agents", "references", "scripts", "assets"):
        (target / directory).mkdir(parents=True, exist_ok=True)

    display_name = args.display_name or " ".join(part.upper() if part == "mcnos" else part.title() for part in args.name.split("-"))
    short_description = args.short_description or f"Run the {display_name} governed workflow safely"
    if len(short_description) < 25:
        short_description += " in MCNOS"
    if len(short_description) > 64:
        short_description = short_description[:64].rstrip()
    hosts = args.host or ["codex", "mcnos-saas"]

    skill_md = f"""---
name: {args.name}
description: {args.description}
---

# {display_name}

Execute one governed MCNOS business workflow.

## Workflow

1. Read [input-output.md](references/input-output.md) and validate the input.
2. Gather only authorized or public evidence and preserve source references.
3. Produce the declared artifacts without inventing missing facts.
4. Apply required policy and approval gates before any external action.
5. Return separate execution and result-quality statuses.

## Stop conditions

Stop with `waiting_input`, `waiting_approval`, or `blocked` when a required input,
approval, permission, or policy condition is not satisfied.
"""
    (target / "SKILL.md").write_text(skill_md, encoding="utf-8")

    openai_yaml = f"""interface:
  display_name: {quoted(display_name)}
  short_description: {quoted(short_description)}
  default_prompt: {quoted(f'Use ${args.name} to execute this governed MCNOS workflow.')}
"""
    (target / "agents" / "openai.yaml").write_text(openai_yaml, encoding="utf-8")

    manifest = f"""schema_version: "1"
skill_id: {quoted(args.name)}
version: {quoted(args.version)}
handler: {quoted(args.handler)}
input_schema: "https://schemas.mcnos.dev/v1/skill-run.schema.json"
output_schema: "https://schemas.mcnos.dev/v1/skill-run.schema.json"
permissions:{yaml_list(args.permission)}
execution:
  hosts:{yaml_list(hosts, 4)}
  cost_class: "medium"
  max_runtime_seconds: 900
  retries: 2
approvals:{yaml_list(args.approval)}
visibility: {quoted(args.visibility)}
release_channel: {quoted(args.release_channel)}
"""
    (target / "agents" / "mcnos.yaml").write_text(manifest, encoding="utf-8")

    reference = """# Input and Output Contract

## Input

Define required identifiers, authorized sources, locale, market, and task-specific fields.

## Output

Define artifacts, evidence references, quality status, missing inputs, and the next gate.

Never mix execution status with result quality. Never claim an external action without a receipt.
"""
    (target / "references" / "input-output.md").write_text(reference, encoding="utf-8")
    (target / "assets" / "output-template.json").write_text(
        json.dumps(
            {
                "execution_status": "waiting_input",
                "result_status": "insufficient",
                "artifacts": [],
                "evidence": [],
                "missing_inputs": [],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return target


def main() -> int:
    args = parse_args()
    try:
        target = create_skill(args)
    except (ValueError, FileExistsError) as error:
        print(f"ERROR: {error}")
        return 1
    print(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
