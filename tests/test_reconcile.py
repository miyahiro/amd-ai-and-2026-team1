#!/usr/bin/env python3
"""照合スクリプト（case-records/scripts/reconcile.py）のテスト。

使い方: python3 -m unittest discover -s tests -p "test_*.py"
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parent.parent / "plugins" / "it-infra-failure-analysis"
          / "skills" / "case-records" / "scripts" / "reconcile.py")


def status(requests="requests: []", updated="2026-01-01T10:00:00+09:00"):
    return f'---\nstage: 4\nupdated: "{updated}"\niteration: 1\niteration_input: M-001\n{requests}\n---\n# 解析状況\n'


def evidence(created="2026-01-01T09:00:00+09:00"):
    return f'---\nid: E-001\ncreated: "{created}"\n---\n'


def question(state, answer="<利用者が記入>"):
    return f"---\nid: Q-001\nstatus: {state}\n---\n## 質問\n確認\n\n## 回答\n{answer}\n"


class ReconcileTest(unittest.TestCase):
    def run_case(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            result = subprocess.run([sys.executable, str(SCRIPT), tmp],
                                    capture_output=True, encoding="utf-8")
        return result.returncode, result.stdout

    def test_clean(self):
        code, out = self.run_case({
            "case/status.md": status(),
            "case/hypotheses.md": "E-001",
            "case/evidence/E-001.md": evidence(),
            "case/decisions.md": "work/review-001.md",
            "work/review-001.md": "ok",
            "share/questions/Q-001.md": question("open"),
        })
        self.assertEqual(code, 0, out)

    def test_all_leaks(self):
        requests = ('requests:\n  - agent: analysis-agent\n    question: "件数: 時間帯別"\n'
                    "    sources: [M-001]\n    output: work/counts.csv\n    ids: [E-002]")
        code, out = self.run_case({
            "case/status.md": status(requests),
            "case/evidence/E-001.md": evidence("2026-01-01T02:00:00Z"),
            "share/questions/Q-001.md": question("draft", "はい"),
            "work/counts.csv": "a",
            "work/review-001.md": "ng",
        })
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("] 1件"), 5, out)

    def test_format_errors(self):
        for text in ("# 解析状況\n- 更新日時: 昨日\n",
                     status("requests: なし"),
                     status(updated="2026-01-01T10:00:00"),
                     status("requests:\n  - agent: analysis-agent")):
            with self.subTest(text=text):
                code, out = self.run_case({"case/status.md": text,
                                           "case/evidence/E-001.md": evidence(),
                                           "case/timeline.md": "E-001"})
                self.assertEqual(code, 2, out)

    def test_wrong_directory(self):
        code, out = self.run_case({"readme.txt": ""})
        self.assertEqual(code, 2, out)


if __name__ == "__main__":
    unittest.main()
