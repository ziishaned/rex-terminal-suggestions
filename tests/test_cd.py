"""Run after building the plugin, with the local Rex server available."""
import os
import tempfile
import unittest
from pathlib import Path

from rex_shell import rex_session, run


class DirectorySuggestions(unittest.TestCase):
    def test_menu_stays_in_place_while_loading_a_child(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / "awesome-rex" / "scripts"
            (scripts / "child").mkdir(parents=True)
            hold = scripts / "hold-listing"
            hold.touch()
            # Hold the real directory generator until we've captured the transition.
            bin_dir = root / "bin"
            bin_dir.mkdir()
            ls = bin_dir / "ls"
            ls.write_text(
                "#!/bin/sh\n"
                "if [ -f hold-listing ]; then\n"
                "  touch listing-started\n"
                "  while [ -f hold-listing ]; do sleep 0.02; done\n"
                "fi\n"
                'exec /bin/ls "$@"\n'
            )
            ls.chmod(0o755)
            (root / ".zshrc").write_text(
                "unset HISTFILE\nPROMPT='test %% '\n"
                'track_delete() { print -r -- deleted >> "$ZDOTDIR/deletions"; zle backward-delete-char; }\n'
                "zle -N track_delete\nbindkey '^?' track_delete\n"
            )

            def corner(screen):
                return next(((y, line.index("┌")) for y, line in enumerate(screen.splitlines()) if "┌" in line), None)

            with rex_session(root, "test-cd-transition", env=[f"PATH={bin_dir}:{os.environ['PATH']}"]) as (block, expect):
                run("rex", "send", "-b", block, "cd awesome-rex/")
                expect(lambda _, rows: rows == ["scripts/"])
                anchor = corner(run("rex", "capture", "-b", block, "--trim"))
                self.assertIsNotNone(anchor)
                run("rex", "send-key", "-b", block, "enter")
                try:
                    expect(lambda screen, _: (scripts / "listing-started").exists() and "cd awesome-rex/scripts/" in screen)
                    screen = run("rex", "capture", "-b", block, "--trim")
                    self.assertEqual(corner(screen), anchor, screen)
                    self.assertIn("│ scripts/", screen)
                    self.assertFalse((root / "deletions").exists())
                    run("rex", "send-key", "-b", block, "enter")
                finally:
                    hold.unlink()
                expect(lambda screen, rows: corner(screen) == anchor and rows == ["child/"]
                       and "test % cd awesome-rex/scripts/" in screen)

    def test_enter_browses_children_before_running_cd(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            leaf = root / "Work Projects" / "客户 (A&B);1" / "assets"
            leaf.mkdir(parents=True)
            (root / "Downloads").mkdir()
            (leaf.parent / "notes.txt").touch()
            (leaf / "logo.png").touch()
            (root / ".zshrc").write_text(
                "unset HISTFILE\nPROMPT='test %% '\n"
                'chpwd() { print -r -- "$PWD" >> "$ZDOTDIR/visited"; }\n'
            )

            with rex_session(root, "test-cd-suggestions") as (block, expect):
                run("rex", "send", "-b", block, "cd ")
                rows = expect(lambda _, rows: "Work Projects/" in rows)
                for _ in range(rows.index("Work Projects/")):
                    run("rex", "send-key", "-b", block, "down")
                command = r"test % cd Work\ Projects/"
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, rows: command in screen and rows == ["客户 (A&B);1/"])
                run("rex", "send-key", "-b", block, "enter")
                child = command + r"客户\ \(A\&B\)\;1/"
                expect(lambda screen, rows: child in screen and rows == ["assets/"])
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, rows: not rows and screen.rstrip().endswith(child + "assets/"))

                visited = root / "visited"
                self.assertFalse(visited.exists())
                run("rex", "send-key", "-b", block, "enter")
                expect(lambda screen, _: screen.rstrip().endswith("test %"))
                self.assertEqual([Path(p).resolve() for p in visited.read_text().splitlines()], [leaf.resolve()])


if __name__ == "__main__":
    unittest.main()
