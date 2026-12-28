"""A save gives unfinished work back whatever the person prefers in Git."""
import os
from pathlib import Path
import unittest
from unittest.mock import patch

import test_squadra as support
from recovery import restore_check, save
from registry import git

# Each one is a file ~/.gitconfig that a person may really have.
PREFERENCES = {
    "none": "",
    "color.ui=always": "[color]\n\tui = always\n",
    "color.diff=always": "[color]\n\tdiff = always\n",
    "diff.colorMoved": "[color]\n\tui = always\n[diff]\n\tcolorMoved = zebra\n",
    "diff.context=0": "[diff]\n\tcontext = 0\n",
    "apply.whitespace=error": "[apply]\n\twhitespace = error\n",
    "apply.whitespace=fix": "[apply]\n\twhitespace = fix\n",
}


class SavePreferences(unittest.TestCase):
    git = support.Workflow.git
    task = support.Workflow.task

    def setUp(self):
        support.Workflow.setUp(self)
        self.git("config", "commit.gpgsign", "false")
        env = patch.dict(os.environ, {"HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1", "XDG_CONFIG_HOME": str(self.home)})
        env.start()
        self.addCleanup(env.stop)

    def contents(self, repo):
        return {str(p.relative_to(repo)): (p.read_bytes(), p.stat().st_mode & 0o100) for p in sorted(repo.rglob("*"))
                if p.is_file() and ".git" not in p.relative_to(repo).parts}

    def comes_back(self, name):
        here, staged = self.contents(self.repo), git(self.repo, "ls-files", "--stage")
        save(self.store, self.base / ("saved " + name), temporary=True)
        result = restore_check(self.base / ("saved " + name), self.base / ("back " + name))
        self.assertEqual(result["status"], "passed")
        back = Path(result["repositories"][0]["restored"])
        self.assertEqual(self.contents(back), here)
        self.assertEqual(git(back, "ls-files", "--stage"), staged)

    def test_unfinished_work_comes_back_with_every_preference(self):
        lines = [f"line {n} \n" for n in range(30)]
        for name in ("changed.txt", "staged.txt"):
            (self.repo / name).write_text("".join(lines))
        (self.repo / "windows.txt").write_bytes(b"one\r\ntwo\r\n")
        (self.repo / "image").write_bytes(b"\0\r\n\xff\n")
        (self.repo / "run").write_text("#!/bin/sh\n")
        self.git("add", ".")
        self.git("commit", "-qm", "two")
        lines[3], lines[20] = "new work\t \n", "other work\r\n"
        (self.repo / "staged.txt").write_text("".join(lines), newline="")
        self.git("add", "staged.txt")
        lines[21] = "after \n"
        for name in ("changed.txt", "staged.txt"):
            (self.repo / name).write_text("".join(lines), newline="")
        (self.repo / "windows.txt").write_bytes(b"one\r\nthree\r\nno end ")
        (self.repo / "image").write_bytes(b"\0\r\n\xfe\n")
        (self.repo / "run").chmod(0o755)
        (self.repo / "new.txt").write_bytes(b"new \r\nwork\n")
        for name, text in PREFERENCES.items():
            with self.subTest(name):
                (self.home / ".gitconfig").write_text(text)
                self.comes_back(name)

    def test_a_project_cloned_with_the_line_ends_of_windows_still_comes_back(self):
        """Git converts on the way out and on the way back: both sides keep the preference of the person."""
        (self.home / ".gitconfig").write_text("[core]\n\tautocrlf = true\n")
        (self.repo / "a.txt").write_bytes(b"one\ntwo\n")
        self.git("add", ".")
        self.git("commit", "-qm", "two")
        for name in ("a.txt", "code.py"):
            (self.repo / name).unlink()
        self.git("checkout", "--", ".")
        self.assertEqual((self.repo / "a.txt").read_bytes(), b"one\r\ntwo\r\n")
        self.comes_back("clean")
        (self.repo / "a.txt").write_bytes(b"one\r\nmine \r\ntwo\r\n")
        self.comes_back("changed")


if __name__ == "__main__":
    unittest.main()
