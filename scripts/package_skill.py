#!/usr/bin/env python3
"""Build a deterministic ZIP and SHA-256 sidecar for one validated skill."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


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
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    skill_dir = args.skill_dir.resolve()
    errors = load_validator()(skill_dir)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    args.output.mkdir(parents=True, exist_ok=True)
    archive = args.output / f"{skill_dir.name}.zip"
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=9) as bundle:
        for path in sorted(item for item in skill_dir.rglob("*") if item.is_file() and "__pycache__" not in item.parts):
            relative = Path(skill_dir.name) / path.relative_to(skill_dir)
            info = ZipInfo(str(relative), date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = (0o755 if path.suffix in {".py", ".sh"} else 0o644) << 16
            bundle.writestr(info, path.read_bytes())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_suffix(".zip.sha256")
    sidecar.write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    print(f"{archive}\n{digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
