"""Run after building the plugin, with the local Rex server available."""
import json
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


DIST = Path(__file__).resolve().parents[1] / "dist"


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True)


class GitBranchSuggestions(unittest.TestCase):
    def test_delete_completes_refs_in_the_shells_current_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".zshrc").write_text("unset HISTFILE\nPROMPT='test %% '\n")
            repo = root / "repo"
            run("git", "init", "-q", "-b", "main", repo)
            run("git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgSign=false", "commit", "-q", "--allow-empty", "-m", "fixture", cwd=repo)
            run("git", "branch", "ELI-12/fix", cwd=repo)
            run("git", "branch", "ELI-34", cwd=repo)
            run("git", "update-ref", "refs/remotes/origin/other", "HEAD", cwd=repo)

            session = json.loads(run("rex", "new", "test-branch-suggestions", "--json",
                                     "--cwd", root, "--env", f"ZDOTDIR={root}", "--shell=none",
                                     "--", DIST / "node", DIST / "terminal.mjs"))
            block = session["initial_windows"][0]["block_ids"][0]
            try:
                def expect(predicate):
                    deadline = time.monotonic() + 8
                    while time.monotonic() < deadline:
                        screen = run("rex", "capture", "-b", block, "--trim")
                        rows = [line.split("│")[1].strip() for line in screen.splitlines()
                                if line.strip().startswith("│") and line.strip().endswith("│")]
                        if predicate(screen, rows):
                            return rows
                        time.sleep(0.05)
                    self.fail(screen)

                expect(lambda screen, _: screen.rstrip().endswith("test %"))
                run("rex", "send", "-b", block, "cd repo")
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, _: "cd repo" in screen and screen.rstrip().endswith("test %"))
                run("rex", "send", "-b", block, "git branch -D ")
                rows = expect(lambda _, rows: "ELI-12/fix" in rows and "ELI-34" in rows)
                self.assertNotIn("main", rows)
                self.assertNotIn("origin/other", rows)

                run("rex", "send", "-b", block, "ELI-12/f")
                expect(lambda _, rows: rows == ["ELI-12/fix"])
                run("rex", "send-key", "-b", block, "tab")
                expect(lambda screen, _: "test % git branch -D ELI-12/fix" in screen)
                run("rex", "send", "-b", block, "ELI")
                expect(lambda _, rows: rows == ["ELI-34"])
            finally:
                run("rex", "kill", session["session_id"])


if __name__ == "__main__":
    unittest.main()
