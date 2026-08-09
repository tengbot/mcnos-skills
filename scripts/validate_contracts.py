#!/usr/bin/env python3
"""Validate schemas and every checked-in JSON contract vector."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    schema_files = sorted((ROOT / "schemas").glob("*.schema.json"))
    schemas = {path.name: json.loads(path.read_text()) for path in schema_files}
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema)) for schema in schemas.values()
    )
    failures = 0
    for name, schema in schemas.items():
        try:
            Draft202012Validator.check_schema(schema)
            print(f"VALID SCHEMA: {name}")
        except Exception as error:
            failures += 1
            print(f"INVALID SCHEMA: {name}: {error}")

    for vector_path in sorted((ROOT / "test-vectors").glob("*.json")):
        vector = json.loads(vector_path.read_text())
        for index, case in enumerate(vector.get("cases", []), start=1):
            schema_name = case.get("schema")
            schema = schemas.get(schema_name)
            if schema is None:
                failures += 1
                print(f"INVALID VECTOR: {vector_path.name} case {index}: unknown schema {schema_name}")
                continue
            errors = sorted(
                Draft202012Validator(schema, registry=registry).iter_errors(case.get("document")),
                key=lambda item: list(item.absolute_path),
            )
            if errors:
                failures += 1
                print(f"INVALID VECTOR: {vector_path.name} case {index}")
                for error in errors:
                    location = "/".join(map(str, error.absolute_path)) or "$"
                    print(f"  - {location}: {error.message}")
            else:
                print(f"VALID VECTOR: {vector_path.name} case {index} -> {schema_name}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
