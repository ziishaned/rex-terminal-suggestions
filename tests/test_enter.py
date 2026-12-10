"""Run after building the plugin, with the local Rex server available."""
import tempfile
import unittest
from pathlib import Path

from rex_shell import rex_session, run


class EnterCompletion(unittest.TestCase):
    def test_enter_runs_the_highlighted_alias_but_tab_leaves_it_editable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".zshrc").write_text(
                "unset HISTFILE\nPROMPT='test %% '\n"
                'git() { print -r -- "$*" >> executed; }\n'
                "alias gst='git status'\nalias gsta='git stash push'\n"
            )
            executed = root / "executed"
            with rex_session(root, "test-alias-enter") as (block, expect):
                for move_down, expected in [(False, ["status"]), (True, ["status", "stash push"])]:
                    run("rex", "send", "-b", block, "gst")
                    expect(lambda _, rows: [row.split()[0] for row in rows[:2]] == ["gst", "gsta"])
                    if move_down:
                        run("rex", "send-key", "-b", block, "down")
                    run("rex", "send-key", "-b", block, "enter")
                    expect(lambda screen, _: screen.rstrip().endswith("test %"))
                    self.assertEqual(executed.read_text().splitlines(), expected)

                run("rex", "send", "-b", block, "gst")
                expect(lambda _, rows: any(row.startswith("gsta ") for row in rows))
                run("rex", "send-key", "-b", block, "down")
                run("rex", "send-key", "-b", block, "tab")
                run("rex", "send", "-b", block, "--", "--keep-index")
                expect(lambda screen, _: "test % gsta --keep-index" in screen)
                self.assertEqual(executed.read_text().splitlines(), ["status", "stash push"])

    def test_enter_inserts_selected_command_and_leaves_it_editable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".zshrc").write_text(
                "unset HISTFILE\nPROMPT='test %% '\n"
                "git() { print -r -- git >> executed; }\n"
                'git-open() { print -r -- "git-open:$*" >> executed; }\n'
            )
            executed = root / "executed"
            with rex_session(root, "test-enter-suggestion") as (block, expect):
                run("rex", "send", "-b", block, "git")
                rows = expect(lambda _, rows: "git-open" in rows)
                for _ in range(rows.index("git-open")):
                    run("rex", "send-key", "-b", block, "down")
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, rows: not rows and screen.rstrip().endswith("test % git-open"))
                self.assertFalse(executed.exists())

                run("rex", "send", "-b", block, "example")
                expect(lambda screen, rows: not rows and screen.rstrip().endswith("test % git-open example"))
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, _: screen.rstrip().endswith("test %"))
                self.assertEqual(executed.read_text(), "git-open:example\n")

                # An exact match has nothing to insert. Enter still accepts the row.
                run("rex", "send", "-b", block, "git")
                expect(lambda _, rows: rows and rows[0] == "git")
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, rows: not rows and screen.rstrip().endswith("test % git"))
                self.assertEqual(executed.read_text(), "git-open:example\n")
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, _: screen.rstrip().endswith("test %"))
                self.assertEqual(executed.read_text(), "git-open:example\ngit\n")


if __name__ == "__main__":
    unittest.main()
