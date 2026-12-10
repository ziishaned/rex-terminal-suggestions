import json
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path


DIST = Path(__file__).resolve().parents[1] / "dist"


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True)


@contextmanager
def rex_session(directory, name, *, env=()):
    session = json.loads(run("rex", "new", name, "--json", "--cwd", directory,
                             "--env", f"ZDOTDIR={directory}", "--shell=none",
                             "--", "/usr/bin/env", *env, DIST / "node", DIST / "terminal.mjs"))
    block = session["initial_windows"][0]["block_ids"][0]

    def expect(predicate):
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            screen = run("rex", "capture", "-b", block, "--trim")
            rows = [line.split("│")[1].strip() for line in screen.splitlines()
                    if line.strip().startswith("│") and line.strip().endswith("│")]
            if predicate(screen, rows):
                return rows
            time.sleep(0.05)
        raise AssertionError(screen)

    try:
        expect(lambda screen, _: screen.rstrip().endswith("test %"))
        yield block, expect
    finally:
        run("rex", "kill", session["session_id"])
