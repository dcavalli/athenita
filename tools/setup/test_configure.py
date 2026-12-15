"""Tests for tools/setup/configure.py.

Run: python3 -I -m unittest discover -s tools/setup -v
"""
import contextlib
import importlib.util
import io
import os
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("configure", os.path.join(HERE, "configure.py"))
configure = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(configure)


class Values(unittest.TestCase):
    def test_every_way_of_writing_a_repo_becomes_the_same_link(self):
        for form in ["octocat/athena", "https://github.com/octocat/athena", "https://github.com/octocat/athena/",
                     "https://github.com/octocat/athena.git", "git@github.com:octocat/athena.git"]:
            with self.subTest(form=form):
                self.assertEqual(configure.clean_repo(form), "https://github.com/octocat/athena")

    def test_a_repo_without_an_owner_is_refused(self):
        for bad in ["athena", "https://gitlab.com/octocat/athena", "octocat/athena/issues", ""]:
            with self.subTest(bad=bad), self.assertRaises(configure.Invalid):
                configure.clean_repo(bad)

    def test_timezone_must_be_a_real_iana_zone(self):
        self.assertEqual(configure.clean_timezone(" Europe/Berlin "), "Europe/Berlin")
        self.assertEqual(configure.clean_timezone("UTC"), "UTC")
        for bad in ["Berlin", "EST", "America/Nowhere", ""]:
            with self.subTest(bad=bad), self.assertRaises(configure.Invalid):
                configure.clean_timezone(bad)

    def test_links_must_be_https_and_fit_in_a_table_cell(self):
        self.assertEqual(configure.clean_url("https://chat.example.com/archives/C123"),
                         "https://chat.example.com/archives/C123")
        for bad in ["http://chat.example.com/c", "chat.example.com/c", "https://a.example.com/x|y", "C0123456789"]:
            with self.subTest(bad=bad), self.assertRaises(configure.Invalid):
                configure.clean_url(bad)

    def test_channel_list_accepts_commas_and_drops_repeats(self):
        self.assertEqual(
            configure.clean_urls("https://c.example.com/a, https://c.example.com/b https://c.example.com/a"),
            "https://c.example.com/a https://c.example.com/b")


class ConnectionsFile(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        self.path = self.dir / "connections.md"
        shutil.copy(configure.CONNECTIONS, self.path)

    def test_the_shipped_file_has_a_row_for_every_key(self):
        self.assertEqual(set(configure.read_values(configure.CONNECTIONS)), set(configure.KEYS))

    def test_a_saved_value_is_read_back_and_nothing_else_changes(self):
        before = self.path.read_text().splitlines()
        configure.write_value("delivery", "https://chat.example.com/archives/D1", self.path)
        after = self.path.read_text().splitlines()
        self.assertEqual(configure.read_values(self.path)["delivery"], "https://chat.example.com/archives/D1")
        changed = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
        self.assertEqual((len(before), len(changed)), (len(after), 1))

    def test_dash_clears_a_value(self):
        configure.write_value("routine", "https://claude.ai/code/routines/abc", self.path)
        configure.write_value("routine", "-", self.path)
        self.assertEqual(configure.read_values(self.path)["routine"], "")
        self.assertIn(f"| `routine` | {configure.UNSET} |", self.path.read_text())

    def test_a_bad_value_is_refused_and_the_file_is_left_alone(self):
        before = self.path.read_text()
        with self.assertRaises(configure.Invalid):
            configure.write_value("timezone", "Mars/Olympus", self.path)
        with self.assertRaises(configure.Invalid):
            configure.write_value("nickname", "x", self.path)
        self.assertEqual(self.path.read_text(), before)

    def test_a_deleted_row_is_reported_instead_of_silently_ignored(self):
        self.path.write_text("\n".join(l for l in self.path.read_text().splitlines() if "`timezone`" not in l) + "\n")
        with self.assertRaises(SystemExit):
            configure.read_values(self.path)


class Check(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        (self.root / "docs").mkdir()
        self.path = self.root / "connections.md"
        shutil.copy(configure.CONNECTIONS, self.path)
        for rel in configure.TEMPLATE_FILES:
            (self.root / rel).write_text("- **Owner:** <your first name>\n")

    def run_check(self, quiet):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = configure.cmd_check(quiet=quiet, path=self.path, root=self.root)
        return code, out.getvalue()

    def test_a_new_copy_is_reported_as_not_finished(self):
        code, out = self.run_check(quiet=True)
        self.assertEqual(code, 1)
        for expected in ("repo", "timezone", "docs/profile.md", "docs/targets.md"):
            self.assertIn(expected, out)

    def test_a_finished_copy_passes_and_the_quiet_check_prints_nothing(self):
        configure.write_value("repo", "octocat/athena", self.path)
        configure.write_value("timezone", "America/New_York", self.path)
        for rel in configure.TEMPLATE_FILES:
            (self.root / rel).write_text("- **Owner:** Sam\n")
        self.assertEqual(self.run_check(quiet=True), (0, ""))
        self.assertEqual(self.run_check(quiet=False)[0], 0)

    def test_optional_values_never_block_the_check(self):
        configure.write_value("repo", "octocat/athena", self.path)
        configure.write_value("timezone", "UTC", self.path)
        for rel in configure.TEMPLATE_FILES:
            (self.root / rel).write_text("filled in\n")
        code, out = self.run_check(quiet=False)
        self.assertEqual(code, 0)
        self.assertIn("not set (optional)", out)


class RoutinePrompt(unittest.TestCase):
    VALUES = {"repo": "https://github.com/octocat/athena", "timezone": "Europe/Berlin",
              "routine": "", "capture_channels": "", "delivery": ""}

    def test_the_shipped_prompt_comes_out_with_no_placeholder_left(self):
        prompt = configure.routine_prompt(self.VALUES)
        self.assertIn("github.com/octocat/athena", prompt)
        self.assertIn("TZ=Europe/Berlin", prompt)
        self.assertNotIn("<owner>", prompt)
        self.assertNotIn("<timezone>", prompt)
        self.assertNotIn("```", prompt)

    def test_it_refuses_to_print_a_prompt_with_holes(self):
        with self.assertRaises(SystemExit):
            configure.routine_prompt({**self.VALUES, "timezone": ""})


if __name__ == "__main__":
    unittest.main()
