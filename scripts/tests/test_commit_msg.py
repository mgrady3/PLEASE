import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HOOK = Path(__file__).resolve().parents[2] / ".githooks" / "commit-msg"


class TestCommitMessageLengths(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="please commit message ")
        self.addCleanup(self.temp.cleanup)
        self.message = Path(self.temp.name) / "message with spaces.txt"

    def run_linter(self, content):
        self.message.write_bytes(content)
        result = subprocess.run(
            [sys.executable, str(HOOK), str(self.message)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(self.message.read_bytes(), content)
        return result

    def test_accepts_exact_limits(self):
        result = self.run_linter(("DEV: " + "A" * 45 + "\n\n" + "B" * 72).encode())
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_title_over_limit(self):
        result = self.run_linter(("DEV: " + "A" * 46 + "\n\nBody.\n").encode())
        self.assertEqual(result.returncode, 1)
        self.assertIn("line 1: title has 51 characters (maximum 50)", result.stderr)

    def test_rejects_body_over_limit(self):
        result = self.run_linter(("DEV: Add hook\n\n" + "B" * 73 + "\n").encode())
        self.assertEqual(result.returncode, 1)
        self.assertIn("line 3: body has 73 characters (maximum 72)", result.stderr)

    def test_accepts_crlf_and_unicode_at_limits(self):
        result = self.run_linter(("DEV: " + "é" * 45 + "\r\n\r\n" + "界" * 72 + "\r\n").encode())
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_unicode_separator_inside_long_physical_title(self):
        for separator in ("\u2028", "\u0085", "\v", "\f"):
            with self.subTest(separator=repr(separator)):
                result = self.run_linter(("A" * 30 + separator + "B" * 30 + "\n").encode())
                self.assertEqual(result.returncode, 1)
                self.assertIn("title has 61 characters", result.stderr)

    def test_checks_comments_urls_trailers_and_scissors(self):
        for line in (
            "# " + "X" * 71,
            "https://example.com/" + "x" * 73,
            "Signed-off-by: " + "X" * 73,
            "# ------------------------ >8 ------------------------\n" + "X" * 73,
        ):
            with self.subTest(line=line):
                result = self.run_linter(("DEV: Add hook\n\n" + line + "\n").encode())
                self.assertEqual(result.returncode, 1)

    def test_reports_each_long_line(self):
        result = self.run_linter(("A" * 51 + "\n\n" + "B" * 73 + "\n" + "C" * 74).encode())
        self.assertEqual(result.returncode, 1)
        for number in (1, 3, 4):
            self.assertIn("line {}:".format(number), result.stderr)

    def test_preserves_line_numbers_after_leading_blank_lines(self):
        result = self.run_linter(("\n\n" + "A" * 51 + "\n").encode())
        self.assertIn("line 3: title has 51 characters", result.stderr)

    def test_leaves_other_commit_conventions_to_review(self):
        result = self.run_linter(b"A short title\n")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_empty_message(self):
        result = self.run_linter(b"\n \n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("message has no title", result.stderr)

    def test_rejects_overlong_leading_whitespace(self):
        result = self.run_linter((" " * 73 + "\nDEV: Add hook\n\nBody.\n").encode())
        self.assertEqual(result.returncode, 1)
        self.assertIn("line 1: body has 73 characters", result.stderr)

    def test_rejects_invalid_utf8(self):
        result = self.run_linter(b"DEV: Invalid \xff\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read UTF-8 message", result.stderr)

    def test_reports_missing_file(self):
        result = subprocess.run(
            [sys.executable, str(HOOK), str(self.message)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot read UTF-8 message", result.stderr)


class TestInstalledCommitHook(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="please git hook ")
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        self.env.update({
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "Hook Test",
            "GIT_AUTHOR_EMAIL": "hook@example.invalid",
            "GIT_COMMITTER_NAME": "Hook Test",
            "GIT_COMMITTER_EMAIL": "hook@example.invalid",
        })
        initialized = self.git("init", "--quiet")
        self.assertEqual(initialized.returncode, 0, initialized.stderr)
        hooks = self.repo / ".githooks"
        hooks.mkdir()
        shutil.copy2(HOOK, hooks / "commit-msg")
        (hooks / "commit-msg").chmod(0o755)
        configured = self.git("config", "core.hooksPath", ".githooks")
        self.assertEqual(configured.returncode, 0, configured.stderr)

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env,
            capture_output=True, text=True, timeout=15,
        )

    def test_git_commit_accepts_valid_message(self):
        result = self.git("commit", "--allow-empty", "-m", "DEV: Check hook", "-m", "Verify the installed hook.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("rev-parse", "--verify", "HEAD").returncode, 0)

    def test_git_editor_accepts_valid_message_without_status(self):
        result = self.git(
            "-c", "core.editor=true", "commit", "--allow-empty", "--edit", "--no-status",
            "-m", "DEV: Check editor", "-m", "Verify the edited message.",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_git_commit_rejects_long_title_without_creating_commit(self):
        result = self.git("commit", "--allow-empty", "-m", "DEV: " + "A" * 46, "-m", "Explain the change.")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("title has 51 characters", result.stderr)
        self.assertNotEqual(self.git("rev-parse", "--verify", "HEAD").returncode, 0)

    def test_git_file_input_rejects_long_body(self):
        message = self.repo / "message with spaces.txt"
        message.write_text("DEV: Check hook\n\n" + "B" * 73 + "\n", encoding="utf-8")
        result = self.git("commit", "--allow-empty", "-F", str(message))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("body has 73 characters", result.stderr)

    def test_git_cleanup_cannot_exempt_long_comments(self):
        for mode in ("default", "strip", "whitespace", "verbatim", "scissors"):
            with self.subTest(mode=mode):
                result = self.git(
                    "commit", "--allow-empty", "--cleanup=" + mode,
                    "-m", "DEV: Check hook", "-m", "# " + "X" * 71,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("body has 73 characters", result.stderr)

    def test_leading_comment_cannot_disguise_long_title(self):
        for prefix in ("#", ";", "NOTE"):
            with self.subTest(prefix=prefix):
                key = "core.commentChar" if len(prefix) == 1 else "core.commentString"
                result = self.git(
                    "-c", key + "=" + prefix, "commit", "--allow-empty", "--cleanup=strip",
                    "-m", prefix + " Short comment\n\n" + "DEV: " + "A" * 55 + "\n\nBody.",
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("title after Git comment cleanup has 60 characters", result.stderr)
                self.assertNotEqual(self.git("rev-parse", "--verify", "HEAD").returncode, 0)

    def test_automatic_comment_marker_fails_with_clear_guidance(self):
        result = self.git(
            "-c", "core.commentChar=auto", "commit", "--allow-empty",
            "-m", "DEV: Check hook", "-m", "Explain the change.",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("set an explicit core.commentChar", result.stderr)


if __name__ == "__main__":
    unittest.main()
