"""Tests voor tools/doc_memory: verliesvrije archivering en lichte groottecontrole.

Doel
    Bewijzen dat ``split`` niets verliest (reconstructie = origineel, byte voor
    byte), dat ``check`` beschadigde archieven als fout meldt, en dat te grote
    bestanden in de standaardmodus alleen een waarschuwing geven, zodat andere
    PR's niet geblokkeerd worden.

Werking
    Elke test bouwt een kleine synthetische repository in ``tmp_path``. De laatste
    test draait ``check`` op de echte repository, zoals de CI dat doet.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "doc_memory" / "doc_memory.py"

_spec = importlib.util.spec_from_file_location("doc_memory", TOOL)
assert _spec and _spec.loader
dm = importlib.util.module_from_spec(_spec)
sys.modules["doc_memory"] = dm  # nodig voor dataclasses
_spec.loader.exec_module(dm)

SAMPLE = (
    "## 2026-11-14 — nieuw werk #101\n\nDetails https://example.com/a en ../docs/x.md\n\n"
    "## 2026-11-02 — ouder werk #77\n\n```\n## geen kop in codeblok\n```\n"
    "sha 0123456789abcdef0123456789abcdef01234567\n\n"
    "## Vaste fase — ongedateerd\n\nDuurzame roadmaptekst.\n\n"
    "## 2026-10-03 — oud #12\n\nOude tekst.\n"
)


def _repo(tmp_path: Path, mode: str = "advisory", target: int = 10) -> tuple[Path, Path]:
    (tmp_path / "handover").mkdir(parents=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "x.md").write_text("x\n", encoding="utf-8")
    (tmp_path / "handover" / "CURRENT_STATE.md").write_text(SAMPLE, encoding="utf-8")
    config = {
        "files": {"handover/CURRENT_STATE.md": {"target_chars": target, "mode": mode}},
        "bootstrap_read_set": ["handover/CURRENT_STATE.md"],
        "duplicate_scan": [],
        "manifest_glob": "**/*.doc-memory.json",
        "infra_scan_globs": ["handover/*.md"],
        "infra_allow_patterns": [],
        "foreign_ref_prefixes": ["Runner-MCP", "AIfordable"],
    }
    cfg = tmp_path / "budget.json"
    cfg.write_text(json.dumps(config), encoding="utf-8")
    return tmp_path, cfg


def _split(root: Path, cfg: Path, *extra: str) -> int:
    return dm.main(
        [
            "--root",
            str(root),
            "--config",
            str(cfg),
            "split",
            "handover/CURRENT_STATE.md",
            "--keep-since",
            "2026-11-10",
            *extra,
        ]
    )


def test_parse_sections_is_exact_and_ignores_code_fences() -> None:
    sections = dm.parse_sections(SAMPLE)
    assert "".join(s.text for s in sections) == SAMPLE
    assert [s.date for s in sections[1:]] == [
        "2026-11-14",
        "2026-11-02",
        None,
        "2026-10-03",
    ]


def test_split_is_lossless_and_keeps_undated_sections(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    original = tmp_path / "original.md"
    original.write_text(SAMPLE, encoding="utf-8")
    assert _split(root, cfg) == 0
    active = (root / "handover" / "CURRENT_STATE.md").read_text(encoding="utf-8")
    assert "nieuw werk" in active and "Vaste fase" in active and "ouder werk" not in active
    assert (root / "handover" / "CURRENT_STATE.archive-2026-11.md").exists()
    assert (root / "handover" / "CURRENT_STATE.archive-2026-10.md").exists()
    manifest = root / "handover" / "CURRENT_STATE.split-2026-11-10.doc-memory.json"
    args = ["--root", str(root), "verify-split", "--manifest", str(manifest)]
    assert dm.main([*args, "--original", str(original)]) == 0


def test_second_split_does_not_duplicate_pointer(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    assert _split(root, cfg) == 0
    assert _split(root, cfg) == 0  # niets meer te archiveren
    active = (root / "handover" / "CURRENT_STATE.md").read_text(encoding="utf-8")
    assert active.count(dm.POINTER_START) == 1


def test_check_detects_modified_archive(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path, target=10**9)
    assert _split(root, cfg) == 0
    archive = root / "handover" / "CURRENT_STATE.archive-2026-10.md"
    archive.write_text(archive.read_text(encoding="utf-8").replace("Oude", "Gewijzigde"))
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 1


def test_verify_detects_broken_relative_link(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    text = SAMPLE.replace(
        "## 2026-10-03 — oud #12\n", "## 2026-10-03 — oud #12\n[x](../docs/x.md)\n"
    )
    (root / "handover" / "CURRENT_STATE.md").write_text(text, encoding="utf-8")
    original = tmp_path / "original.md"
    original.write_text(text, encoding="utf-8")
    assert _split(root, cfg, "--archive-dir", "handover/archive") == 0
    manifest = root / "handover" / "archive" / "CURRENT_STATE.split-2026-11-10.doc-memory.json"
    args = ["--root", str(root), "verify-split", "--manifest", str(manifest)]
    assert dm.main([*args, "--original", str(original)]) == 1


def test_advisory_budget_never_blocks_but_enforce_does(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path, mode="advisory", target=10)
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 0
    root2, cfg2 = _repo(tmp_path / "b", mode="enforce", target=10)
    assert dm.main(["--root", str(root2), "--config", str(cfg2), "check"]) == 1


def test_infra_scan_warns_without_failing(tmp_path: Path, capsys) -> None:
    root, cfg = _repo(tmp_path, target=10**9)
    (root / "handover" / "NOTE.md").write_text("host 192.168.1.20\n", encoding="utf-8")
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 0
    assert "private_ipv4=1" in capsys.readouterr().out


def test_repository_check_passes_in_default_mode() -> None:
    assert dm.main(["--root", str(ROOT), "check"]) == 0


def test_split_refuses_to_archive_infrastructure_data(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    path = root / "handover" / "CURRENT_STATE.md"
    path.write_text(SAMPLE.replace("Oude tekst.", "Oude tekst op 10.1.2.3."), encoding="utf-8")
    assert _split(root, cfg) == 1
    assert not (root / "handover" / "CURRENT_STATE.archive-2026-10.md").exists()


def test_check_fails_on_infrastructure_data_in_archive(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path, target=10**9)
    archive = root / "handover" / "CURRENT_STATE.archive-2026-09.md"
    archive.write_text("## 2026-09-01 — x\n\npad /home/someone/x\n", encoding="utf-8")
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 1


def test_open_work_stays_visible_and_resplit_is_lossless(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    open_items = tmp_path / "open.json"
    open_items.write_text(
        json.dumps([{"number": 77, "title": "ouder open werk"}, {"number": 101, "title": "x"}]),
        encoding="utf-8",
    )
    assert _split(root, cfg, "--open-items", str(open_items)) == 0
    active_path = root / "handover" / "CURRENT_STATE.md"
    active = active_path.read_text(encoding="utf-8")
    assert "#77 ouder open werk" in active  # alleen in archief besproken, nog open
    assert "- #12 " not in active  # gesloten: niet opgesomd
    # Tweede split met latere datum: blok wordt vervangen, origineel blijft reconstrueerbaar.
    before = tmp_path / "before.md"
    before.write_text(active, encoding="utf-8")
    args = [
        "--root",
        str(root),
        "--config",
        str(cfg),
        "split",
        "handover/CURRENT_STATE.md",
    ]
    assert dm.main([*args, "--keep-since", "2026-11-20", "--open-items", str(open_items)]) == 0
    assert active_path.read_text(encoding="utf-8").count(dm.POINTER_START) == 1
    manifest = root / "handover" / "CURRENT_STATE.split-2026-11-20.doc-memory.json"
    verify = ["--root", str(root), "verify-split", "--manifest", str(manifest)]
    assert dm.main([*verify, "--original", str(before)]) == 0


def test_foreign_repository_references_are_ignored() -> None:
    text = "Runner-MCP #669 en eigen #42 en AIfordable issue #585"
    assert dm.local_issue_refs(text, ["Runner-MCP", "AIfordable"]) == {42}


def test_frozen_copy_must_stay_byte_identical(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path, target=10**9)
    frozen = root / "FULL.md"
    frozen.write_text("origineel\n", encoding="utf-8")
    config = json.loads(cfg.read_text(encoding="utf-8"))
    config["frozen_files"] = {"FULL.md": dm.sha256_text("origineel\n")}
    cfg.write_text(json.dumps(config), encoding="utf-8")
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 0
    frozen.write_text("gewijzigd\n", encoding="utf-8")
    assert dm.main(["--root", str(root), "--config", str(cfg), "check"]) == 1


def test_insert_and_archive_undated_stay_lossless(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    original = tmp_path / "original.md"
    original.write_text(SAMPLE, encoding="utf-8")
    lanes = tmp_path / "lanes.md"
    lanes.write_text("## Actuele toestand per lane\n\n- A7: WAIT\n", encoding="utf-8")
    assert _split(root, cfg, "--insert", str(lanes), "--archive-undated", "^## Vaste fase") == 0
    active = (root / "handover" / "CURRENT_STATE.md").read_text(encoding="utf-8")
    assert "Actuele toestand per lane" in active and "Vaste fase" not in active
    assert (root / "handover" / "CURRENT_STATE.archive-undated.md").exists()
    manifest = root / "handover" / "CURRENT_STATE.split-2026-11-10.doc-memory.json"
    args = ["--root", str(root), "verify-split", "--manifest", str(manifest)]
    assert dm.main([*args, "--original", str(original)]) == 0


def _git_repo(tmp_path: Path) -> tuple[Path, Path]:
    import subprocess

    root, cfg = _repo(tmp_path, target=10**9)
    for cmd in (
        ["git", "init", "-q"],
        ["git", "config", "user.email", "t@example.invalid"],
        ["git", "config", "user.name", "t"],
        ["git", "add", "-A"],
        ["git", "commit", "-qm", "basis"],
    ):
        subprocess.run(cmd, cwd=root, check=True)
    return root, cfg


def test_precommit_blocks_new_infrastructure_data_and_writes_receipt(
    tmp_path: Path, monkeypatch
) -> None:
    import subprocess

    root, cfg = _git_repo(tmp_path)
    monkeypatch.chdir(root)
    note = root / "handover" / "NOTE.md"
    note.write_text("## Notitie\n\nalles schoon\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    args = ["--root", str(root), "--config", str(cfg), "precommit"]
    assert dm.main(args) == 0
    tree = subprocess.run(
        ["git", "write-tree"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()
    receipt = json.loads((root / ".git" / "doc-memory" / "receipts" / f"{tree}.json").read_text())
    assert receipt["result"] == "PASS" and receipt["tree_sha"] == tree
    note.write_text("## Notitie\n\nhost 192.168.7.7\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    assert dm.main(args) == 1


def test_install_hook_targets_markdown_only(tmp_path: Path, monkeypatch) -> None:
    root, _cfg = _git_repo(tmp_path)
    monkeypatch.chdir(root)
    assert dm.main(["--root", str(root), "install-hook"]) == 0
    hook = (root / ".git" / "hooks" / "pre-commit").read_text()
    assert "grep -q '\\.md$'" in hook and "precommit" in hook

def test_split_keeps_dated_owner_rules_and_marked_sections(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    path = root / "handover" / "CURRENT_STATE.md"
    permanent = (
        "\n## 2026-10-01 — Eigenaarsbesluit\n\nAltijd verder werken.\n"
        "\n## 2026-10-02 — Werkbeleid\n\n"
        "<!-- DOC_MEMORY_KEEP_ACTIVE:BEGIN -->\n"
        "Vaste instructie.\n<!-- DOC_MEMORY_KEEP_ACTIVE:END -->\n"
    )
    path.write_text(SAMPLE + permanent, encoding="utf-8")
    assert _split(root, cfg) == 0
    assert permanent.strip() in path.read_text(encoding="utf-8")
    assert not (root / "handover" / "CURRENT_STATE.archive-2026-10.md").read_text(
        encoding="utf-8"
    ).count("Vaste instructie.")


def test_split_refuses_agents_even_when_explicitly_requested(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    path = root / "AGENTS.md"
    path.write_text(SAMPLE, encoding="utf-8")
    assert dm.main(
        ["--root", str(root), "--config", str(cfg), "split", "AGENTS.md",
         "--keep-since", "2026-11-10"]
    ) == 1
    assert path.read_text(encoding="utf-8") == SAMPLE
    assert not list(root.glob("AGENTS.archive-*.md"))


def test_required_policy_must_remain_literal_and_active(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path, target=10**9)
    path = root / "AGENTS.md"
    policy = "Altijd de volgende uitvoerbare taak oppakken."
    config = json.loads(cfg.read_text(encoding="utf-8"))
    config["required_active_policy"] = {"AGENTS.md": policy}
    cfg.write_text(json.dumps(config), encoding="utf-8")
    path.write_text(policy, encoding="utf-8")
    args = ["--root", str(root), "--config", str(cfg), "check"]
    assert dm.main(args) == 0
    path.write_text("Na iedere taak stoppen.", encoding="utf-8")
    (root / "AGENTS.archive-2026-11.md").write_text(policy, encoding="utf-8")
    assert dm.main(args) == 1


def test_split_keeps_undated_owner_rule_even_with_archive_pattern(tmp_path: Path) -> None:
    root, cfg = _repo(tmp_path)
    path = root / "handover" / "CURRENT_STATE.md"
    rule = "\n## Eigenaarsregel — blijvend\n\nBlijf doorwerken.\n"
    path.write_text(SAMPLE + rule, encoding="utf-8")
    assert _split(root, cfg, "--archive-undated", "Eigenaarsregel") == 0
    assert rule.strip() in path.read_text(encoding="utf-8")
    assert not list((root / "handover").glob("CURRENT_STATE.archive-undated.md"))


def test_weekly_retention_keeps_recent_boundary_undated_and_owner():
    from datetime import date, timedelta

    today = date(2026, 12, 13)
    text = "".join(
        f"## {today - timedelta(days=i)} - change {i}\n\nWork.\n\n"
        for i in range(60, -1, -1)
    )
    text += (
        "## 2026-01-01 - owner decision\n\nRetain.\n\n"
        "## Unknown date\n\nRetain.\n"
    )
    sections = dm.parse_sections(text)
    moved = dm.weekly_candidates(sections, today)
    assert len(moved) == 30
    assert all(dm.weekly_date(s) < today - timedelta(days=30) for s in moved)
    assert all("owner decision" not in s.heading for s in moved)
    assert all(s.date for s in moved)
    assert not dm.weekly_candidates(dm.parse_sections(
        "## 2020-01-01 - one\n\nx\n"
    ), today)


def test_weekly_retention_preserves_at_least_thirty_and_date_ties():
    from datetime import date, timedelta

    today = date(2026, 12, 13)
    text = "".join(
        f"## {today - timedelta(days=90+i)} - change {i}\n\nWork.\n\n"
        for i in range(40)
    )
    sections = dm.parse_sections(text)
    assert len(dm.weekly_candidates(sections, today)) == 10
    text += "## 2026-08-16 - recent edit\nDOC_MEMORY_UPDATED: 2026-12-10\n"
    assert all("recent edit" not in s.heading
               for s in dm.weekly_candidates(dm.parse_sections(text), today))
    # Equal dates at the 30th position are conservatively retained.
    same = "".join(f"## 2026-01-01 - item {i}\n\nx\n\n" for i in range(50))
    assert not dm.weekly_candidates(dm.parse_sections(same), today)


def test_fixed_backup_exact_append_dedupe_and_tamper():
    original = "## old\n\nText with accent: \u00e9.\n\n".encode()
    initial = dm.backup_append(dm.BACKUP_HEADER.encode(), [original])
    assert dm.backup_records(initial) == [original]
    assert dm.backup_append(initial, [original, b"Text with accent"]) == initial
    updated = dm.backup_append(initial, [b"new\n\n"])
    assert updated.startswith(initial)
    assert dm.backup_records(updated) == [original, b"new\n\n"]
    try:
        dm.backup_records(updated.replace(b"new", b"bad"))
    except ValueError:
        pass
    else:
        raise AssertionError("corruption accepted")


def test_weekly_apply_exact_review_open_refs_and_noop(tmp_path):
    from datetime import date, timedelta

    rel = "handover/CURRENT_STATE.md"
    path = tmp_path / rel
    path.parent.mkdir()
    original = "".join(
        f"## {date(2026, 9, 1) + timedelta(days=i)} - item {i}\n\n"
        + ("Open #777.\n\n" if i == 0 else "Historical.\n\n")
        for i in range(40)
    ).encode()
    path.write_bytes(original)
    import os
    import subprocess

    def git(*args, env=None):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], capture_output=True,
            check=True, env=env,
        ).stdout

    git("init")
    git("config", "user.name", "Doc memory test")
    git("config", "user.email", "test@example.invalid")
    git("add", ".")
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-10-01T12:00:00Z",
               GIT_COMMITTER_DATE="2026-10-01T12:00:00Z")
    git("commit", "-m", "pre-cutoff source", env=env)
    cfg = tmp_path / "budget.json"
    cfg.write_text(json.dumps({"infra_allow_patterns": []}), encoding="utf-8")
    review = tmp_path / "review.json"
    candidates = dm.weekly_candidates(dm.parse_sections(original.decode()), date(2026, 12, 13))
    assert len(candidates) == 10
    review.write_text(json.dumps({rel: [s.sha256 for s in candidates]}), encoding="utf-8")
    items = tmp_path / "open.json"
    items.write_text('[{"number":777}]', encoding="utf-8")
    common = ["--root", str(tmp_path), "--config", str(cfg), "weekly",
              "--as-of", "2026-12-13", "--recent-base", "HEAD", "--reviewed", str(review),
              "--open-items", str(items)]
    dest = tmp_path / dm.backup_path(rel)
    assert dm.main(common) == 0
    assert path.read_bytes() == original and not dest.exists()
    assert dm.main(common + ["--apply"]) == 0
    assert path.read_bytes() == original and not dest.exists()
    items.write_text("[]", encoding="utf-8")
    assert dm.main(common + ["--apply"]) == 0
    stored = dest.read_bytes()
    assert dm.backup_records(stored) == [s.text.encode() for s in candidates]
    assert path.read_bytes() == "".join(
        s.text for s in dm.parse_sections(original.decode()) if s not in candidates
    ).encode()
    assert dm.main(common + ["--apply"]) == 0
    assert dest.read_bytes() == stored


def test_fixed_backup_ci_detects_modified_record(tmp_path):
    rel = "roadmap/ROADMAP.md"
    dest = tmp_path / dm.backup_path(rel)
    dest.parent.mkdir()
    raw = dm.backup_append(dm.BACKUP_HEADER.encode(), [b"original\n"])
    dest.write_bytes(raw)
    assert not dm.check_fixed_backups(tmp_path)
    dest.write_bytes(raw.replace(b"original", b"modified"))
    assert dm.check_fixed_backups(tmp_path)


def test_fixed_backup_valid_replacement_is_not_append_only(tmp_path):
    import subprocess

    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], capture_output=True, check=True
        )

    git("init")
    git("config", "user.name", "Doc memory test")
    git("config", "user.email", "test@example.invalid")
    path = tmp_path / dm.backup_path("roadmap/ROADMAP.md")
    path.parent.mkdir()
    raw = dm.backup_append(dm.BACKUP_HEADER.encode(), [b"old\n"])
    path.write_bytes(raw)
    git("add", ".")
    git("commit", "-m", "original backup")
    path.write_bytes(dm.backup_append(raw, [b"new\n"]))
    assert not dm.check_fixed_backups(tmp_path, "HEAD")
    path.write_bytes(dm.backup_append(dm.BACKUP_HEADER.encode(), [b"replacement\n"]))
    assert dm.check_fixed_backups(tmp_path, "HEAD")
    path.unlink()
    assert dm.check_fixed_backups(tmp_path, "HEAD")


def test_weekly_git_baseline_keeps_recent_edit(tmp_path):
    import os
    import subprocess
    from datetime import date, timedelta

    def git(*args, env=None):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], capture_output=True,
            check=True, env=env,
        ).stdout

    rel = "handover/CURRENT_STATE.md"
    path = tmp_path / rel
    path.parent.mkdir()
    original = "".join(
        f"## {date(2026, 8, 1) + timedelta(days=i)} - item {i}\\n\\nOld.\\n\\n"
        for i in range(40)
    ).replace("\\n", "\n")
    path.write_text(original, encoding="utf-8", newline="\n")
    git("init")
    git("config", "user.name", "Doc memory test")
    git("config", "user.email", "test@example.invalid")
    git("add", ".")
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-10-01T12:00:00Z",
               GIT_COMMITTER_DATE="2026-10-01T12:00:00Z")
    git("commit", "-m", "old snapshot", env=env)
    changed = original.replace("Old.", "Recently edited.", 1)
    path.write_text(changed, encoding="utf-8", newline="\n")
    prior = dm.recent_baseline(tmp_path, "HEAD", date(2026, 12, 13))
    sections = dm.parse_sections(changed)
    candidates = dm.weekly_candidates(sections, date(2026, 12, 13))
    assert len(candidates) == 10
    assert candidates[0].sha256 not in prior[rel]
    assert all(s.sha256 in prior[rel] for s in candidates[1:])
