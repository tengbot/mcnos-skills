#!/usr/bin/env python3
"""Validate the portable and MCNOS-specific contracts of one skill folder."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import yaml


NAME_RE = re.compile(r"^mcnos-[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?$")
PERMISSION_RE = re.compile(r"^[a-z][a-z0-9-]*:[a-z][a-z0-9-]*$")
HANDLER_RE = re.compile(r"^[a-z][a-z0-9.-]+$")
APPROVALS = {"campaign_direction", "final_channel_content", "learning_writeback"}
EXECUTION_STATUSES = {"queued", "running", "waiting_input", "waiting_approval", "succeeded", "failed", "cancelled"}
RESULT_STATUSES = {"complete", "partial", "insufficient", "blocked", "stale"}
FORBIDDEN_PATTERNS = {
    "absolute macOS user path": re.compile(r"/" + r"Users/[^/\s]+/"),
    "absolute Windows user path": re.compile(r"[A-Za-z]:\\\\" + r"Users\\\\"),
    "private key": re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    "OpenAI-style secret": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub token": re.compile(r"\bgh[oprsu]_[A-Za-z0-9]{20,}\b"),
    "AWS access key": re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
}


def load_skill_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not match:
        raise ValueError("SKILL.md must start with valid YAML frontmatter")
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError("SKILL.md frontmatter must be a mapping")
    return data, text


def is_nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_manifest(data: Any, skill_name: str, errors: list[str]) -> None:
    if not isinstance(data, dict):
        errors.append("agents/mcnos.yaml must be a mapping")
        return
    required = {"schema_version", "skill_id", "version", "handler", "input_schema", "output_schema", "permissions", "execution", "approvals", "visibility", "release_channel"}
    missing = sorted(required - set(data))
    if missing:
        errors.append(f"agents/mcnos.yaml missing: {', '.join(missing)}")
        return
    if data["schema_version"] != "1":
        errors.append("schema_version must be the string '1'")
    if data["skill_id"] != skill_name:
        errors.append("skill_id must match the skill folder and frontmatter name")
    if not is_nonempty_string(data["version"]) or not SEMVER_RE.fullmatch(data["version"]):
        errors.append("version must be SemVer")
    if not is_nonempty_string(data["handler"]) or not HANDLER_RE.fullmatch(data["handler"]):
        errors.append("handler must be a lowercase allow-list key")
    for field in ("input_schema", "output_schema"):
        if not is_nonempty_string(data[field]):
            errors.append(f"{field} must be a non-empty schema identifier")
    permissions = data["permissions"]
    if not isinstance(permissions, list) or any(not isinstance(item, str) or not PERMISSION_RE.fullmatch(item) for item in permissions):
        errors.append("permissions must contain unique resource:action scopes")
    elif len(permissions) != len(set(permissions)):
        errors.append("permissions must be unique")
    approvals = data["approvals"]
    if not isinstance(approvals, list) or any(item not in APPROVALS for item in approvals):
        errors.append("approvals contains an unsupported gate")
    elif len(approvals) != len(set(approvals)):
        errors.append("approvals must be unique")
    execution = data["execution"]
    if not isinstance(execution, dict):
        errors.append("execution must be a mapping")
    else:
        hosts = execution.get("hosts")
        if not isinstance(hosts, list) or not hosts or any(host not in {"codex", "mcnos-saas"} for host in hosts):
            errors.append("execution.hosts must contain codex or mcnos-saas")
        if execution.get("cost_class") not in {"low", "medium", "high"}:
            errors.append("execution.cost_class is invalid")
        runtime = execution.get("max_runtime_seconds")
        retries = execution.get("retries")
        if not isinstance(runtime, int) or not 1 <= runtime <= 3600:
            errors.append("execution.max_runtime_seconds must be 1..3600")
        if not isinstance(retries, int) or not 0 <= retries <= 5:
            errors.append("execution.retries must be 0..5")
    if "channel:publish" in permissions and "final_channel_content" not in approvals:
        errors.append("channel:publish requires final_channel_content approval")
    if data["visibility"] not in {"public", "private", "official"}:
        errors.append("visibility is invalid")
    if data["release_channel"] not in {"stable", "beta", "internal"}:
        errors.append("release_channel is invalid")


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    required_paths = ["SKILL.md", "agents/openai.yaml", "agents/mcnos.yaml", "references", "scripts", "assets"]
    for relative in required_paths:
        if not (skill_dir / relative).exists():
            errors.append(f"missing required path: {relative}")
    if errors:
        return errors

    try:
        frontmatter, skill_text = load_skill_frontmatter(skill_dir / "SKILL.md")
    except (OSError, ValueError, yaml.YAMLError) as error:
        return [str(error)]
    if set(frontmatter) != {"name", "description"}:
        errors.append("SKILL.md frontmatter must contain only name and description")
    name = frontmatter.get("name")
    if not isinstance(name, str) or not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append("skill name must be mcnos-* lowercase hyphen-case and <=64 characters")
    elif name != skill_dir.name:
        errors.append("skill folder must exactly match frontmatter name")
    description = frontmatter.get("description")
    if not is_nonempty_string(description) or len(description) > 1024:
        errors.append("description must contain 1..1024 characters")
    if len(skill_text.splitlines()) > 500:
        errors.append("SKILL.md must be <=500 lines")

    nested_refs = [path for path in (skill_dir / "references").rglob("*") if path.is_file() and path.parent != skill_dir / "references"]
    if nested_refs:
        errors.append("reference files must be one level deep")

    try:
        openai = yaml.safe_load((skill_dir / "agents" / "openai.yaml").read_text(encoding="utf-8"))
        interface = openai.get("interface", {}) if isinstance(openai, dict) else {}
        short = interface.get("short_description")
        default_prompt = interface.get("default_prompt")
        if not is_nonempty_string(interface.get("display_name")):
            errors.append("agents/openai.yaml requires interface.display_name")
        if not isinstance(short, str) or not 25 <= len(short) <= 64:
            errors.append("interface.short_description must be 25..64 characters")
        if not isinstance(default_prompt, str) or f"${name}" not in default_prompt:
            errors.append("interface.default_prompt must mention $skill-name")
    except (OSError, yaml.YAMLError) as error:
        errors.append(f"invalid agents/openai.yaml: {error}")

    try:
        manifest = yaml.safe_load((skill_dir / "agents" / "mcnos.yaml").read_text(encoding="utf-8"))
        validate_manifest(manifest, name if isinstance(name, str) else skill_dir.name, errors)
    except (OSError, yaml.YAMLError) as error:
        errors.append(f"invalid agents/mcnos.yaml: {error}")

    for path in skill_dir.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".yaml", ".yml", ".json", ".py", ".sh"}:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for label, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"{path.relative_to(skill_dir)} contains forbidden {label}")
        if path.suffix == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as error:
                errors.append(f"invalid JSON in {path.relative_to(skill_dir)}: {error}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path)
    args = parser.parse_args()
    errors = validate_skill(args.skill_dir.resolve())
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"VALID: {args.skill_dir.resolve()}")
    print(f"STATUS_ENUMS: {len(EXECUTION_STATUSES)} execution, {len(RESULT_STATUSES)} result")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
