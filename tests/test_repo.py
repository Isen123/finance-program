# -*- coding: utf-8 -*-
"""仓库自检：语法、疑似密钥、README 相对链接。不连交易所，不需要第三方库。"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv"}

CRED_RE = re.compile(
    r"""(?i)\b(api[_-]?key|api[_-]?secret|passphrase|password|appcode|cookie|authorization)\s*=\s*['"]([A-Za-z0-9_\-+/=.]{16,})['"]"""
)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.S)


def iter_files(suffix=None):
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        if suffix and p.suffix != suffix:
            continue
        yield p


class TestRepoLayout(unittest.TestCase):
    def test_top_level_dirs_exist(self):
        for name in ("strategies", "execution", "data", "research", "case_studies", "tests"):
            self.assertTrue((ROOT / name).is_dir(), "缺少目录: " + name)

    def test_python_files_compile(self):
        bad = []
        for p in iter_files(".py"):
            try:
                compile(p.read_bytes(), str(p), "exec")
            except SyntaxError as exc:
                bad.append("{}: {}".format(p.relative_to(ROOT), exc))
        self.assertEqual(bad, [], "\n".join(bad))

    def test_no_hardcoded_credentials(self):
        hits = []
        for p in iter_files(".py"):
            text = p.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), 1):
                if "getenv" in line or "environ" in line:
                    continue
                m = CRED_RE.search(line)
                if m:
                    hits.append("{}:{}: {}".format(p.relative_to(ROOT), lineno, line.strip()[:100]))
        self.assertEqual(hits, [], "\n".join(hits))

    def test_readme_relative_links(self):
        missing = []
        for p in ROOT.rglob("README.md"):
            if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
                continue
            text = FENCE_RE.sub("", p.read_text(encoding="utf-8"))
            for target in LINK_RE.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path_part = target.split("#")[0].strip()
                if not path_part:
                    continue
                if not (p.parent / path_part).exists():
                    missing.append("{} -> {}".format(p.relative_to(ROOT), target))
        self.assertEqual(missing, [], "\n".join(missing))


if __name__ == "__main__":
    unittest.main()
