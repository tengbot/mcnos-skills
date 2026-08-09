#!/usr/bin/env python3
"""Validate every skill below a repository skills directory."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = ROOT / "skills" / "mcnos-create-skill" / "scripts" / "validate_mcnos_skill.py"


def load_validator():
    spec = importlib.util.spec_from_file_location("mcnos_skill_validator", VALIDATOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load MCNOS validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate_skill


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skills-root", type=Path, default=ROOT / "skills")
    args = parser.parse_args()
    validate_skill = load_validator()
    skill_dirs = sorted(path for path in args.skills_root.resolve().iterdir() if path.is_dir() and (path / "SKILL.md").exists())
    if not skill_dirs:
        print("ERROR: no skills found")
        return 1
    failures = 0
    for skill_dir in skill_dirs:
        errors = validate_skill(skill_dir)
        if errors:
            failures += 1
            print(f"INVALID: {skill_dir}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"VALID: {skill_dir}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
