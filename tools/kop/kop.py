# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: kop-cli | Aangemaakt in versie: 0.1.229 | Datum: 2026-11-30 | Doel: Alleen nieuwe eigen broncode gecontroleerd voorzien van eigenaarskop
"""Small offline KOP CLI. Git is the only source of new-file status; no staging."""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from check_kop_header import COMMENTS, SKIP_DIRS, first_comment, validate

# This list is deliberately closed. Never accept user-supplied extensions.
SOURCE_SUFFIXES = frozenset({
    ".py", ".js", ".jsx", ".ts", ".tsx", ".sh", ".bash", ".ps1",
    ".css", ".scss", ".c", ".h", ".cpp", ".hpp",
})
SPDX = ("# SPDX-", "// SPDX-")
CODING = re.compile(r"^#.*coding[:=]\s*[-\w.]+")
VERSION = re.compile(r"^[0-9A-Za-z][0-9A-Za-z.+_-]{0,39}$")


class Refused(ValueError):
    """An action that must not touch the working tree."""


def git(root: Path | None, *args: str) -> bytes:
    command = ["git", *( ["-C", str(root)] if root is not None else []), *args]
    return subprocess.run(command, capture_output=True, check=True).stdout


def project_root() -> Path:
    return Path(os.fsdecode(git(None, "rev-parse", "--show-toplevel").strip())).resolve()


def new_index_paths(root: Path) -> set[str]:
    names = git(root, "diff", "--cached", "--diff-filter=A", "--name-only", "-z")
    return {os.fsdecode(name) for name in names.split(b"\0") if name}


def allowed(name: str) -> bool:
    parts = Path(name).parts
    return (len(parts) > 0 and not any(part.casefold() in SKIP_DIRS for part in parts[:-1])
            and Path(name).suffix.lower() in SOURCE_SUFFIXES)


def clean_text(label: str, value: str) -> str:
    if (
        not value or value.strip() != value or value.upper() in {"TODO", "?", "<...>"}
        or len(value) > 160 or any(ord(char) < 32 or char == "|" for char in value)
    ):
        raise Refused(f"{label}: ongeldig of onveilig veld")
    return value


def owner_for_root(root: Path) -> tuple[str, str]:
    try:
        from identify_project import inspect
    except ImportError as exc:
        raise Refused("PROJECT_IDENTITY-scanner ontbreekt (PR #1111 is vereist)") from exc
    identity = inspect(root)
    if identity is None or Path(identity["root"]) != root:
        raise Refused("geen geldige PROJECT_IDENTITY in de Git-root")
    return clean_text("Eigenaar", identity["owner"]), clean_text("Project", identity["project"])


def insertion(source: bytes, suffix: str, header: str) -> bytes:
    if not source or b"\0" in source or len(source) > 2_000_000:
        raise Refused("leeg, binair of te groot bronbestand")
    try:
        content = source.decode("utf-8-sig")
    except UnicodeError as exc:
        raise Refused("alleen UTF-8-broncode wordt aangepast") from exc
    bom = b"\xef\xbb\xbf" if source.startswith(b"\xef\xbb\xbf") else b""
    if any(ord(char) < 32 and char not in "\t\r\n\f" for char in content):
        raise Refused("bron bevat niet-tekstuele controletekens")
    if "\r" in content.replace("\r\n", ""):
        raise Refused("gemengde of ongewone regeleinden")
    new_line = "\r\n" if "\r\n" in content else "\n"
    if new_line == "\r\n" and "\n" in content.replace("\r\n", ""):
        raise Refused("gemengde regeleinden")
    lines = content.splitlines(keepends=True)
    if not lines:
        raise Refused("bronbestand is leeg")
    index = 0
    if lines[0].startswith("#!"):
        if suffix not in {".py", ".sh", ".bash", ".js", ".ts"}:
            raise Refused("onverwachte shebang voor dit bestandstype")
        if not lines[0].endswith(("\n", "\r\n")):
            raise Refused("shebang zonder regeleinde")
        index = 1
    if suffix == ".py" and index < len(lines) and CODING.match(lines[index]):
        if not lines[index].endswith(("\n", "\r\n")):
            raise Refused("coderingsregel zonder regeleinde")
        index += 1
    if suffix == ".py" and any(
        CODING.match(lines[i]) for i in range(index, min(2, len(lines)))
    ):
        raise Refused("coderingsregel op onzekere positie in eerste twee regels")
    while index < len(lines) and lines[index].lstrip().startswith(SPDX):
        if not lines[index].endswith(("\n", "\r\n")):
            raise Refused("SPDX-commentaar zonder regeleinde")
        index += 1
    if suffix in {".css", ".scss", ".c", ".h", ".cpp", ".hpp"} and (
        content.lstrip().startswith("/* SPDX")
    ):
        raise Refused("SPDX-blokcommentaar vereist handmatige headerplaatsing")
    # A CSS @charset must occupy the beginning of a stylesheet; no safe generic insertion.
    if (suffix in {".css", ".scss"}
            and content.lstrip("\ufeff \t\r\n").lower().startswith("@charset")):
        raise Refused("stylesheet met @charset: handmatige plaatsing vereist")
    if suffix in {".js", ".jsx", ".ts", ".tsx"} and index < len(lines) and (
        lines[index].startswith("///")
        or lines[index].startswith(("// @flow", "// @ts-check", "// @ts-nocheck",
                                       "// @jsx", "// @jsxImportSource"))
    ):
        raise Refused("bron heeft verplichte compilercommentaar bovenaan")
    if suffix in {".sh", ".bash"} and index < len(lines) and (
        lines[index].startswith("# shellcheck")
    ):
        raise Refused("shellcheck-richtlijn bovenaan moet behouden blijven")
    prefix = COMMENTS[suffix]
    if not prefix:
        raise Refused("onbekende commentaarstijl")
    comment = f"{prefix}{header}{' */' if prefix == '/* ' else ''}{new_line}"
    return bom + ("".join(lines[:index]) + comment + "".join(lines[index:])).encode("utf-8")


def add(path: str, purpose: str, version: str, program: str | None) -> str:
    root = project_root()
    name = Path(path)
    if name.is_absolute():
        try:
            rel = name.relative_to(root).as_posix()
        except ValueError as exc:
            raise Refused("bestand ligt buiten Git-root") from exc
    else:
        rel = name.as_posix()
    if not allowed(rel) or rel.startswith("../") or "/../" in rel:
        raise Refused("bestandstype of pad niet op de vaste broncode-allowlist")
    if rel not in new_index_paths(root):
        raise Refused("bestand is niet als nieuw toegevoegd in de Git-index")
    target = root / rel
    if target.resolve() != target.absolute() or not target.is_file() or target.is_symlink():
        raise Refused("geen regulier direct bronbestand of bevat symlink")
    meta = target.stat()
    if not stat.S_ISREG(meta.st_mode):
        raise Refused("geen regulier bronbestand")
    if not (meta.st_mode & 0o222) or not os.access(target, os.W_OK):
        raise Refused("bronbestand is niet schrijfbaar")
    original = target.read_bytes()
    if original != git(root, "show", ":" + rel):
        raise Refused("werkbestand wijkt af van index; eerst bewust opnieuw stagen")
    if not VERSION.fullmatch(version):
        raise Refused("versie is vereist in expliciet en veilig formaat")
    owner, project = owner_for_root(root)
    purpose = clean_text("Doel", purpose)
    program = clean_text("Programma", program or target.stem)
    header = (f"KOP | Eigenaar: {owner} | Project: {project} | Programma: {program} | "
              f"Aangemaakt in versie: {version} | Datum: {datetime.now(UTC).date().isoformat()} | "
              f"Doel: {purpose}")
    if re.search(rb"(?i)(do not edit|@generated|auto-generated)", original[:1024]):
        raise Refused("gegenereerde broncode mag niet worden aangepast")
    if b"KOP |" in original[:2048]:
        raise Refused("bestand bevat al een KOP; geen dubbele kop plaatsen")
    output = insertion(original, target.suffix.lower(), header)
    if first_comment(rel, output) is None or validate(rel, output) is not None:
        raise Refused("gegenereerde KOP is niet geldig volgens bestaande checker")
    # Atomic replacement: keep original bytes intact if a write fails.
    descriptor, temp = tempfile.mkstemp(prefix=".kop-", dir=target.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(output)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp, stat.S_IMODE(meta.st_mode))
        if target.read_bytes() != original or target.is_symlink():
            raise Refused("bestand is intussen gewijzigd")
        os.replace(temp, target)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)
    return rel


def check(base: str | None) -> int:
    root = project_root()
    if base:
        if base.startswith("-") or "\0" in base:
            raise Refused("ongeldige basisreferentie")
        names = git(root, "diff", "--diff-filter=A", "--name-only", "-z", f"{base}...HEAD")
        paths = {os.fsdecode(n) for n in names.split(b"\0") if n}
        objects = ((p, git(root, "show", f"HEAD:{p}")) for p in paths if allowed(p))
    else:
        objects = ((p, git(root, "show", ":" + p)) for p in new_index_paths(root) if allowed(p))
    owner, project = owner_for_root(root)
    failures: list[tuple[str, str]] = []
    for path, source in objects:
        comment = first_comment(path, source)
        reason = (
            "geen geldig niet-leeg UTF-8-bronbestand"
            if comment is None else validate(path, source)
        )
        if reason is None and comment:
            for key, expected in (("Eigenaar", owner), ("Project", project)):
                match = re.search(r"(?:^|\|)\s*" + key + r":\s*([^|]*)", comment)
                if match is None or match.group(1).strip() != expected:
                    reason = f"{key} wijkt af van PROJECT_IDENTITY"
                    break
        if reason:
            failures.append((path, reason))
    for path, reason in sorted(failures):
        print(f"KOP {path}: {reason}")
    if failures:
        print(f"KOP: FAIL ({len(failures)} nieuwe bronbestanden)")
        return 1
    print("KOP: PASS (alle nieuwe ondersteunde bronbestanden)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="KOP: enkel nieuwe eigen broncode, stdlib-only")
    commands = parser.add_subparsers(dest="command", required=True)
    insert = commands.add_parser("add", help="Voeg KOP toe aan een nieuw staged bronbestand")
    insert.add_argument("file")
    insert.add_argument("--doel", required=True)
    insert.add_argument("--versie", required=True)
    insert.add_argument("--programma")
    scan = commands.add_parser("check", help="Alleen-lezen controle voor lokaal gebruik of CI")
    scan.add_argument("--base", help="In CI: vergelijking met bv. origin/main (merge-base)")
    identify = commands.add_parser("identify", help="Read-only projectherkenning uit PR #1111")
    identify.add_argument("path")
    opts = parser.parse_args(argv)
    try:
        if opts.command == "add":
            path = add(opts.file, opts.doel, opts.versie, opts.programma)
            print(f"KOP: toegevoegd aan {path} (niet automatisch gestaged)")
            return 0
        if opts.command == "check":
            return check(opts.base)
        from identify_project import inspect
        result = inspect(Path(opts.path))
        if result is None:
            print("PROJECT=UNKNOWN")
            return 1
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (Refused, FileNotFoundError, OSError, subprocess.CalledProcessError, ImportError) as exc:
        print(f"KOP: geweigerd: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
