"""Validate every method JSON in /methods/ against the Pydantic Method model,
and every translation in /methods/translations/ against its English method.

Used by:
  * pre-commit hook (fast local feedback)
  * CI workflow `pr-method-validate.yml` on PRs touching methods/**
  * manual: `python scripts/validate_methods.py`

Exit codes:
  0  - all methods valid
  1  - at least one validation error (all errors printed before exit)
  2  - usage error (e.g. methods/ does not exist)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from methodos.guide import parse_guide
from methodos.ingest import asset_problems
from methodos.models import Method
from methodos.translations import Translation, translation_problems


def translation_errors(methods_dir: Path, methods: dict[str, Method]) -> list[str]:
    """Outdated wording is not an error here; `audit_catalog.py` reports it."""
    errors: list[str] = []
    for path in sorted(methods_dir.glob("translations/*/*.json")):
        method = methods.get(path.stem)
        if method is None:
            errors.append(f"{path}: no valid method '{path.stem}' to translate")
            continue
        raw = path.read_text(encoding="utf-8")
        try:
            tr = Translation.model_validate_json(raw)
        except ValidationError as e:
            errors.append(f"{path}: {e}")
            continue
        guide = parse_guide((methods_dir / f"{path.stem}.md").read_text(encoding="utf-8"))
        errors.extend(f"{path}: {p}" for p in translation_problems(tr, method, guide))
        if path.parent.name == "de" and "ß" in raw:
            errors.append(f"{path}: Swiss spelling writes 'ss', not 'ß'")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--methods-dir",
        type=Path,
        default=Path("methods"),
        help="Directory containing method JSON files (default: methods/)",
    )
    args = parser.parse_args()

    if not args.methods_dir.is_dir():
        print(f"error: {args.methods_dir} is not a directory", file=sys.stderr)
        return 2

    files = sorted(args.methods_dir.glob("*.json"))
    if not files:
        print(f"warning: no JSON files found in {args.methods_dir}")
        return 0

    errors: list[str] = []
    seen_ids: dict[str, Path] = {}
    methods: dict[str, Method] = {}

    for path in files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{path}: invalid JSON: {e}")
            continue

        try:
            method = Method.model_validate(data)
        except ValidationError as e:
            errors.append(f"{path}: {e}")
            continue

        if path.stem != method.id:
            errors.append(
                f"{path}: filename stem '{path.stem}' must equal id '{method.id}' (mismatch)"
            )
            continue

        md = path.with_suffix(".md")
        if not md.exists():
            errors.append(f"{path}: missing companion {md.name}")
            continue

        if missing := asset_problems(method, args.methods_dir):
            errors.extend(f"{path}: {m}" for m in missing)
            continue

        if method.id in seen_ids:
            errors.append(
                f"{path}: duplicate id '{method.id}' (also defined in {seen_ids[method.id]})"
            )
            continue
        seen_ids[method.id] = path
        methods[method.id] = method

    errors.extend(translation_errors(args.methods_dir, methods))

    if errors:
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        print(f"\n{len(errors)} validation error(s)", file=sys.stderr)
        return 1

    print(f"All {len(files)} method(s) valid.")
    if n := len(list(args.methods_dir.glob("translations/*/*.json"))):
        print(f"All {n} translation(s) line up with their English method.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
