"""Run after building the plugin, with the local Rex server available."""
import tempfile
import unittest
from pathlib import Path

from rex_shell import rex_session, run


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

            with rex_session(root, "test-branch-suggestions") as (block, expect):
                run("rex", "send", "-b", block, "cd repo")
                expect(lambda _, rows: rows)
                run("rex", "send-key", "-b", block, "escape")
                expect(lambda screen, rows: not rows and screen.rstrip().endswith("test % cd repo"))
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


if __name__ == "__main__":
    unittest.main()
