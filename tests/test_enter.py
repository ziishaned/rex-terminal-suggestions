"""Run after building the plugin, with the local Rex server available."""
import tempfile
import unittest
from pathlib import Path

from rex_shell import rex_session, run


class EnterCompletion(unittest.TestCase):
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
