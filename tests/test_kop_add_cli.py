# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: kop-add-tests | Aangemaakt in versie: 0.1.229 | Datum: 2026-11-30 | Doel: Git-nieuwheid, commentaarveiligheid, broncontrole en weigeringen testen
"""Dependency-free integration tests for KOP on disposable local Git repositories."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "tools" / "kop" / "kop.py"
MARKER = ("schema=blacksp1d3r.project-identity/v1\n"
          "owner=Blacksp1d3r\nproject=Runner-MCP\n"
          "repository=Blacksp1d3r/Runner-MCP\npurpose=Projectherkenning\n")


class KOPTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "KOP Tests")
        self.git("config", "user.email", "kop@example.invalid")
        (self.root / "PROJECT_IDENTITY").write_text(MARKER, encoding="utf-8")
        self.git("add", "PROJECT_IDENTITY")
        self.git("commit", "-qm", "root identity")

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True,
                              text=True, check=True)

    def run_kop(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(TOOL), *args], cwd=self.root,
                              text=True, capture_output=True, check=False)

    def new_file(self, name: str, content: str) -> Path:
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        self.git("add", "--", name)
        return target

    def add(self, name: str, **kwargs: str) -> subprocess.CompletedProcess[str]:
        parameters = ["add", name, "--doel", kwargs.get("purpose", "Tests verwerken"),
                      "--versie", kwargs.get("version", "0.1.229")]
        if "program" in kwargs:
            parameters.extend(["--programma", kwargs["program"]])
        return self.run_kop(*parameters)

    def test_python_shebang_encoding_and_git_index_is_not_staged_by_tool(self) -> None:
        source = "#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\nprint('ok')\n"
        target = self.new_file("service.py", source)
        self.assertEqual(self.add("service.py").returncode, 0)
        content = target.read_text(encoding="utf-8")
        self.assertTrue(content.startswith(
            "#!/usr/bin/env python3\n# -*- coding: utf-8 -*-\n# KOP |"))
        self.assertTrue(content.endswith("print('ok')\n"))
        self.assertEqual(self.git("show", ":service.py").stdout, source)
        self.assertEqual(self.run_kop("check").returncode, 1)
        self.git("add", "service.py")
        self.assertEqual(self.run_kop("check").returncode, 0)

    def test_check_base_uses_committed_added_paths_only(self) -> None:
        root_commit = self.git("rev-parse", "HEAD").stdout.strip()
        self.new_file("src/check.js", "console.log('ok');\n")
        self.assertEqual(self.add("src/check.js").returncode, 0)
        self.git("add", "src/check.js")
        self.git("commit", "-qm", "new source")
        self.assertEqual(self.run_kop("check", "--base", root_commit).returncode, 0)
        self.assertEqual(self.run_kop("check", "--base", "-danger").returncode, 2)

    def test_existing_tracked_code_is_never_modified(self) -> None:
        target = self.root / "existing.py"
        target.write_text("print(1)\n", encoding="utf-8")
        self.git("add", "existing.py")
        self.git("commit", "-qm", "old file")
        self.assertEqual(self.add("existing.py").returncode, 2)
        self.assertEqual(target.read_text(encoding="utf-8"), "print(1)\n")

    def test_unstaged_and_dirty_staged_code_are_refused(self) -> None:
        target = self.new_file("dirty.py", "print(1)\n")
        target.write_text("print(2)\n", encoding="utf-8")
        self.assertEqual(self.add("dirty.py").returncode, 2)
        self.assertEqual(target.read_text(encoding="utf-8"), "print(2)\n")
        unstaged = self.root / "unstaged.py"
        unstaged.write_text("pass\n", encoding="utf-8")
        self.assertEqual(self.add("unstaged.py").returncode, 2)

    def test_no_document_binary_or_data_writes(self) -> None:
        for suffix in (".pdf", ".md", ".docx", ".xlsx", ".json", ".csv", ".yaml", ".xml"):
            with self.subTest(suffix=suffix):
                target = self.root / ("sample" + suffix)
                target.write_text("test\n", encoding="utf-8")
                self.assertEqual(self.add(target.name).returncode, 2)
                self.assertEqual(target.read_text(encoding="utf-8"), "test\n")

    def test_generated_and_vendor_excluded(self) -> None:
        for prefix in ("vendor", "generated", "node_modules", "dist", "fixtures", ".venv"):
            with self.subTest(prefix=prefix):
                name = prefix + "/program.py"
                target = self.new_file(name, "pass\n")
                self.assertEqual(self.add(name).returncode, 2)
                self.assertEqual(target.read_text(encoding="utf-8"), "pass\n")

    def test_css_and_c_header_comment_forms(self) -> None:
        for suffix in (".css", ".scss", ".c", ".h", ".cpp", ".hpp"):
            with self.subTest(suffix=suffix):
                name = "source" + suffix
                target = self.new_file(name, "/* source */\n")
                self.assertEqual(self.add(name).returncode, 0)
                content = target.read_text(encoding="utf-8")
                expected = "// KOP |" if suffix in (".cpp", ".hpp") else "/* KOP |"
                self.assertTrue(content.startswith(expected), content)
                self.git("add", name)
                self.assertEqual(self.run_kop("check").returncode, 0)

    def test_css_charset_refused_without_change(self) -> None:
        target = self.new_file("style.css", '@charset "UTF-8";\nbody {}\n')
        self.assertEqual(self.add("style.css").returncode, 2)
        self.assertTrue(target.read_text(encoding="utf-8").startswith('@charset'))

    def test_spdx_preserved_and_lines_unchanged(self) -> None:
        source = "# SPDX-License-Identifier: MIT\nprint(1)\n"
        target = self.new_file("licensed.py", source)
        self.assertEqual(self.add("licensed.py").returncode, 0)
        self.assertTrue(target.read_text(encoding="utf-8").startswith(
            "# SPDX-License-Identifier: MIT\n# KOP |"))
        self.assertTrue(target.read_text(encoding="utf-8").endswith("print(1)\n"))

    def test_header_already_present_is_rejected(self) -> None:
        header = ("# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | Programma: old | "
                  "Aangemaakt in versie: 1.0 | Datum: 2026-11-30 | Doel: Testen\n")
        target = self.new_file("again.py", header + "print(1)\n")
        self.assertNotEqual(self.add("again.py").returncode, 0)
        self.assertEqual(target.read_text(encoding="utf-8"), header + "print(1)\n")

    def test_invalid_identity_is_refused(self) -> None:
        target = self.new_file("unknown.py", "print(1)\n")
        (self.root / "PROJECT_IDENTITY").write_text("not-valid", encoding="utf-8")
        self.assertEqual(self.add("unknown.py").returncode, 2)
        self.assertEqual(target.read_text(encoding="utf-8"), "print(1)\n")

    def test_pipe_newline_and_placeholder_values_refused(self) -> None:
        target = self.new_file("purpose.py", "print(1)\n")
        for value in ("a|b", "a\nb", "  leading", "", "TODO", "?"):
            with self.subTest(value=value):
                self.assertNotEqual(self.add("purpose.py", purpose=value).returncode, 0)
                self.assertEqual(target.read_text(encoding="utf-8"), "print(1)\n")

    def test_symlink_refused(self) -> None:
        destination = self.root / "real.py"
        destination.write_text("pass\n", encoding="utf-8")
        (self.root / "fake.py").symlink_to(destination)
        self.git("add", "fake.py")
        self.assertEqual(self.add("fake.py").returncode, 2)
        self.assertEqual(destination.read_text(encoding="utf-8"), "pass\n")

    def test_identify_delegates_to_existing_scanner(self) -> None:
        result = self.run_kop("identify", str(self.root))
        self.assertEqual(result.returncode, 0)
        self.assertIn('"project": "Runner-MCP"', result.stdout)

    def test_check_never_skips_empty_or_binary_code(self) -> None:
        baseline = self.git("rev-parse", "HEAD").stdout.strip()
        empty = self.new_file("empty.py", "")
        binary = self.new_file("binary.py", "\x00")
        for options in ((), ("--base", baseline)):
            if options:
                self.git("commit", "-qm", "add invalid source files")
            result = self.run_kop("check", *options)
            self.assertEqual(result.returncode, 1)
            self.assertIn("empty.py", result.stdout)
            self.assertIn("binary.py", result.stdout)
            self.assertEqual(empty.read_bytes(), b"")
            self.assertEqual(binary.read_bytes(), b"\x00")

    def test_check_does_not_change_any_file(self) -> None:
        target = self.new_file("wrong.js", "console.log(1)\n")
        before = target.read_bytes()
        self.assertEqual(self.run_kop("check").returncode, 1)
        self.assertEqual(target.read_bytes(), before)

    def test_nonstandard_python_coding_location_refused(self) -> None:
        source = "# Copyright 2026\n# coding: utf-8\nprint(1)\n"
        target = self.new_file("meta.py", source)
        self.assertEqual(self.add("meta.py").returncode, 2)
        self.assertEqual(target.read_text(encoding="utf-8"), source)

    def test_ts_check_header_and_shellcheck_directive_refused(self) -> None:
        ts = self.new_file("strict.ts", "// @ts-check\nconst x = 1;\n")
        sh = self.new_file("lint.sh", "# shellcheck shell=bash\necho ok\n")
        self.assertEqual(self.add("strict.ts").returncode, 2)
        self.assertEqual(self.add("lint.sh").returncode, 2)
        self.assertTrue(ts.read_text(encoding="utf-8").startswith("// @ts-check"))
        self.assertTrue(sh.read_text(encoding="utf-8").startswith("# shellcheck"))

    def test_immutable_mode_and_vendor_case_are_refused(self) -> None:
        target = self.new_file("readonly.py", "print(1)\n")
        target.chmod(0o444)
        self.assertEqual(self.add("readonly.py").returncode, 2)
        self.assertEqual(target.read_text(encoding="utf-8"), "print(1)\n")
        vendor = self.new_file("Vendor/skip.py", "pass\n")
        self.assertEqual(self.add("Vendor/skip.py").returncode, 2)
        self.assertEqual(vendor.read_text(encoding="utf-8"), "pass\n")

    def test_generated_marker_and_binary_control_refused(self) -> None:
        generated = self.new_file("autocode.py", "# DO NOT EDIT; generated\npass\n")
        binary = self.new_file("control.py", "print(\"\x01\")\n")
        self.assertEqual(self.add("autocode.py").returncode, 2)
        self.assertEqual(self.add("control.py").returncode, 2)
        self.assertTrue(generated.read_text(encoding="utf-8").startswith("# DO NOT EDIT"))
        self.assertIn("\x01", binary.read_text(encoding="utf-8"))

    def test_spdx_without_newline_and_block_spdx_are_refused(self) -> None:
        no_newline = self.new_file("spdx.py", "# SPDX-License-Identifier: MIT")
        block = self.new_file("spdx.c", "/* SPDX-License-Identifier: MIT */\nint x;\n")
        self.assertEqual(self.add("spdx.py").returncode, 2)
        self.assertEqual(self.add("spdx.c").returncode, 2)
        self.assertEqual(no_newline.read_text(encoding="utf-8"),
                         "# SPDX-License-Identifier: MIT")
        self.assertTrue(block.read_text(encoding="utf-8").startswith("/* SPDX"))

    def test_check_refuses_forged_header_identity(self) -> None:
        for index, (owner, project) in enumerate((
            ("AnotherOwner", "Runner-MCP"),
            ("Blacksp1d3r", "OtherProject"),
        )):
            name = f"forged{index}.py"
            header = (
                f"# KOP | Eigenaar: {owner} | Project: {project} | "
                "Programma: probe | Aangemaakt in versie: 0.1.232 | "
                "Datum: 2026-12-02 | Doel: Tests verwerken\n"
            )
            self.new_file(name, header + "print(1)\n")
            result = self.run_kop("check")
            self.assertEqual(result.returncode, 1)
            self.assertIn("PROJECT_IDENTITY", result.stdout)

    def test_check_base_refuses_forged_identity(self) -> None:
        baseline = self.git("rev-parse", "HEAD").stdout.strip()
        source = (
            "# KOP | Eigenaar: Forged | Project: Runner-MCP | Programma: probe | "
            "Aangemaakt in versie: 0.1.232 | Datum: 2026-12-02 | "
            "Doel: Tests verwerken\nprint(1)\n"
        )
        self.new_file("forged.py", source)
        self.git("commit", "-qm", "test forged identity")
        result = self.run_kop("check", "--base", baseline)
        self.assertEqual(result.returncode, 1)
        self.assertIn("PROJECT_IDENTITY", result.stdout)

    def test_check_refuses_duplicate_project_fields(self) -> None:
        source = (
            "# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | "
            "Project: Other | Programma: dup | Aangemaakt in versie: 0.1.232 | "
            "Datum: 2026-12-02 | Doel: Tests verwerken\npass\n"
        )
        self.new_file("duplicate.py", source)
        result = self.run_kop("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("dubbel", result.stdout)

    def test_check_refuses_impossible_calendar_date(self) -> None:
        source = (
            "# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | "
            "Programma: impossible | Aangemaakt in versie: 0.1.232 | "
            "Datum: 2026-02-29 | Doel: Tests verwerken\npass\n"
        )
        self.new_file("impossible.py", source)
        result = self.run_kop("check")
        self.assertEqual(result.returncode, 1)
        self.assertIn("kalenderdatum", result.stdout)

    def test_check_accepts_real_leap_date(self) -> None:
        source = (
            "# KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | "
            "Programma: leap | Aangemaakt in versie: 0.1.232 | "
            "Datum: 2028-02-29 | Doel: Tests verwerken\npass\n"
        )
        self.new_file("leap.py", source)
        result = self.run_kop("check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_existing_readonly_document_checker_is_preserved(self) -> None:
        content = (
            "---\ntitle: demo\n---\n"
            "<!-- KOP | Eigenaar: Blacksp1d3r | Project: Runner-MCP | "
            "Programma: docs | Aangemaakt in versie: 0.1.232 | "
            "Datum: 2026-12-02 | Doel: Tests verwerken -->\n"
        )
        self.new_file("valid.md", content)
        checker = TOOL.with_name("check_kop_header.py")

        def readonly() -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [sys.executable, str(checker), "--staged", "--strict"],
                cwd=self.root, capture_output=True, text=True, check=False,
            )
        self.assertEqual(readonly().returncode, 0)
        self.new_file("invalid.md", "No header\n")
        self.new_file("invalid.yaml", "a: 1\n")
        self.new_file("invalid.toml", "a = 1\n")
        self.assertEqual(readonly().returncode, 1)
        self.assertEqual(self.run_kop("check").returncode, 0)
        self.assertEqual((self.root / "valid.md").read_text(encoding="utf-8"), content)

    def test_windows_crlf_source_is_preserved(self) -> None:
        target = self.root / "windows.py"
        source = b"#!/usr/bin/env python3\r\nprint('ok')\r\n"
        target.write_bytes(source)
        self.git("add", "windows.py")
        self.assertEqual(self.add("windows.py").returncode, 0)
        data = target.read_bytes()
        self.assertTrue(data.startswith(b"#!/usr/bin/env python3\r\n# KOP | "))
        self.assertTrue(data.endswith(b"print('ok')\r\n"))
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))

    def test_utf8_bom_is_preserved(self) -> None:
        target = self.root / "bom.py"
        source = b"\xef\xbb\xbfprint('ok')\n"
        target.write_bytes(source)
        self.git("add", "bom.py")
        self.assertEqual(self.add("bom.py").returncode, 0)
        data = target.read_bytes()
        self.assertTrue(data.startswith(b"\xef\xbb\xbf# KOP | "))
        self.assertTrue(data.endswith(b"print('ok')\n"))

    def test_shell_script_executable_permission_survives_add(self) -> None:
        target = self.root / "task.sh"
        source = "#!/bin/sh\nprintf '%s\\n' ok\n"
        target.write_text(source, encoding="utf-8")
        target.chmod(0o755)
        self.git("add", "task.sh")
        self.assertEqual(self.add("task.sh").returncode, 0)
        self.assertEqual(target.stat().st_mode & 0o777, 0o755)
        self.assertTrue(target.read_text(encoding="utf-8").startswith(
            "#!/bin/sh\n# KOP | "))

    def test_js_compiler_directive_refused(self) -> None:
        target = self.new_file("typed.ts", "/// <reference types=\"node\" />\nlet a = 1;\n")
        self.assertEqual(self.add("typed.ts").returncode, 2)
        self.assertTrue(target.read_text(encoding="utf-8").startswith("///"))


if __name__ == "__main__":
    unittest.main()
