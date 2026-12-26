"""Record which English text a translation was made from.

Run it after writing or updating methods/translations/<lang>/<Id>.json. It sets
`source_hash`, and refuses when the translation does not line up with the
English entry. Stamping says "I have read the current English text and this
translation matches it", so never stamp only to silence `stale-translation`.

    python scripts/stamp_translation.py de SWOT World_Cafe
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from pydantic import ValidationError

from methodos.guide import parse_guide
from methodos.models import Method
from methodos.translations import Translation, source_hash, translation_path, translation_problems


def stamp(methods_dir: Path, lang: str, method_id: str) -> list[str]:
    """Write the hash. Returns the problems that stopped it, if any."""
    try:
        method = Method.model_validate_json((methods_dir / f"{method_id}.json").read_text("utf-8"))
        guide = parse_guide((methods_dir / f"{method_id}.md").read_text("utf-8"))
        path = translation_path(methods_dir, lang, method_id)
        data = json.loads(path.read_text("utf-8")) | {"source_hash": source_hash(method, guide)}
        problems = translation_problems(Translation.model_validate(data), method, guide)
    except (OSError, ValueError, ValidationError) as e:
        return [str(e)]
    if not problems:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("lang", help="e.g. de")
    parser.add_argument("ids", nargs="+", metavar="ID")
    parser.add_argument("--methods-dir", type=Path, default=Path("methods"))
    args = parser.parse_args()
    failed = False
    for method_id in args.ids:
        for problem in stamp(args.methods_dir, args.lang, method_id):
            print(f"{method_id}: {problem}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
