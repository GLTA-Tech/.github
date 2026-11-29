"""Runs the main watch's shell step, taken from the workflow file itself, against a stand-in `gh`."""

import os
import pathlib
import subprocess
import tempfile
import textwrap
import unittest

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows" / "main-watch.yml"

# Stand-in gh: answers from env vars and logs every call to $GH_LOG, one per line (newlines as |).
FAKE_GH = """#!/bin/sh
printf '%s' "$*" | tr '\\n' '|' >> "$GH_LOG"
echo >> "$GH_LOG"
case "$*" in
  *collaborators/*/permission*)
    # Like gh on a 404: the error body goes to stdout, then a failing exit.
    [ "$FAKE_ROLE" = missing ] && { echo '{"message":"not a user","status":"404"}'; exit 1; }
    echo "$FAKE_ROLE" ;;
  *compare/*) printf '%s\\n' "- aaa111 First" "- bbb222 Second" ;;
  *commits/*) echo "- ccc333 Only" ;;
esac
"""


def run_step():
    """The `run: |` block of the workflow's step, dedented."""
    lines = WORKFLOW.read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "run: |")
    indent = len(lines[start]) - len(lines[start].lstrip())
    body = []
    for line in lines[start + 1:]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent:
            break
        body.append(line)
    return textwrap.dedent("\n".join(body))


class MainWatchTest(unittest.TestCase):
    def watch(self, role, before="1" * 40, pusher="vol"):
        with tempfile.TemporaryDirectory() as tmp:
            gh = pathlib.Path(tmp, "gh")
            gh.write_text(FAKE_GH)
            gh.chmod(0o755)
            log = pathlib.Path(tmp, "log")
            log.touch()
            env = dict(os.environ, PATH=f"{tmp}:{os.environ['PATH']}", GH_LOG=str(log), FAKE_ROLE=role,
                       REPO="GLTA-Tech/demo", PUSHER=pusher, BEFORE=before, AFTER="2" * 40,
                       SERVER="https://github.com")
            result = subprocess.run(["bash", "-c", run_step()], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            return log.read_text().splitlines()

    def issues(self, calls):
        return [c for c in calls if c.startswith("issue create")]

    def test_maintainer_push_is_not_flagged(self):
        for role in ("admin", "maintain"):
            self.assertEqual(self.issues(self.watch(role)), [], role)

    def test_volunteer_push_opens_an_issue_listing_the_range(self):
        calls = self.watch("write")
        [issue] = self.issues(calls)
        self.assertIn("--label unreviewed-on-main", issue)
        self.assertIn("pushed by vol", issue)
        self.assertIn("aaa111 First", issue)
        self.assertIn("bbb222 Second", issue)
        self.assertTrue(any(c.startswith("label create unreviewed-on-main") for c in calls))

    def test_push_without_a_range_lists_the_head_commit(self):
        for before in ("0" * 40, ""):
            [issue] = self.issues(self.watch("write", before=before))
            self.assertIn("ccc333 Only", issue)

    def test_someone_without_access_is_flagged(self):
        [issue] = self.issues(self.watch("missing", pusher="some-bot"))
        self.assertIn("(role: none)", issue)
        self.assertNotIn("404", issue)


if __name__ == "__main__":
    unittest.main()
