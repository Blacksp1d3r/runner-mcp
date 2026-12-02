# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: project-root-identity | Aangemaakt in versie: 0.1.228 | Datum: 2026-11-30 | Doel: Alleen-lezen projectidentiteit van een directory bepalen
"""Read-only project identification; a root marker does not grant host authority."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

MARKER = "PROJECT_IDENTITY"
SCHEMA = "blacksp1d3r.project-identity/v1"
REQUIRED = ("owner", "project", "repository", "purpose")


def inspect(target: Path) -> dict[str, str] | None:
    """Read the nearest supported marker from an existing path, never guess from names."""
    path = target.expanduser().resolve(strict=False)
    if not path.exists():
        return None
    root = path if path.is_dir() else path.parent
    for folder in (root, *root.parents):
        marker = folder / MARKER
        if marker.is_symlink():
            return None
        if not marker.is_file():
            # A nested Git worktree is a separate project, not its parent's identity.
            if (folder / ".git").exists():
                return None
            continue
        try:
            if marker.stat().st_size > 4096:
                return None
            fields: dict[str, str] = {}
            for raw in marker.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    return None
                key, value = (part.strip() for part in line.split("=", 1))
                if key in fields or key not in (*REQUIRED, "schema") or not value:
                    return None
                fields[key] = value
            if fields.get("schema") != SCHEMA or any(not fields.get(key) for key in REQUIRED):
                return None
            if fields["repository"].casefold() != (
                "blacksp1d3r/" + fields["project"].replace("!", "")
            ).casefold():
                return None
            if fields["owner"].casefold() != fields["repository"].split("/", 1)[0].casefold():
                return None
            return {"root": str(folder), **fields}
        except (OSError, UnicodeError):
            return None
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Identify a project by PROJECT_IDENTITY marker")
    parser.add_argument("path", help="Existing file or directory; no server changes")
    args = parser.parse_args()
    result = inspect(Path(args.path))
    if result is None:
        print("PROJECT=UNKNOWN (geen geldige PROJECT_IDENTITY in bovenliggende mappen)")
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
