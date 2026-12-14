#!/usr/bin/env python3
"""簡易版プラグイン向けテストワークスペースの作成

使い方: python3 tests/setup_lite_workspaces.py
tests/fixtures の資料から tests/workspaces-lite/case-XX を作り直す（既存の成果物は消える）。
ケースの内容は tests/cases/lite-cases.md を参照。
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
OUT = HERE / "workspaces-lite"

MATERIALS = {
    "case-01": [],
    "case-02": ["sample_archive.zip"],
    "case-03": ["big_router.log"],
    "case-04": ["big_router.log"],
    "case-05": ["big_router.log"],
    "case-06": ["big_router.log", "switch_events.log", "incident_report.md"],
    "case-07": ["big_router.log", "incident_report.md"],
    "case-08": ["big_router.log", "rtr-br01-config.txt", "incident_report.md"],
    "case-09": ["manual_excerpt.md", "history.csv", "incident_report.md"],
    "case-10": [],
    "case-11": ["big_router.log", "incident_report.md"],
}

AGENTS = """# {case} テスト用ワークスペース

障害解析のワークスペース。`lite-workflow` スキルの規則に従う。
"""

CASE10_CASE = """# 案件: 1F の一部ユーザーが新規接続できない

## 申告
2026年11月17日 10:45 頃から、1F の一部ユーザーがインターネットへ新規に接続できない。既存の通信は継続している。2F は正常。

## 緊急度
中。業務は一部継続している。

## 資料
M-001 big_router.log（取り込み済み）

## 質問
| ID | 質問と必要な理由 | 状態 | 回答 |
|---|---|---|---|

## 次のアクション
報告書（暫定回答）を作成する。対処案の候補: ルータの再起動（担当者案）、リンクの物理確認、変換テーブルの上限の引き上げ。

## 終了
"""

CASE10_FINDINGS = """# 解析の記録

## 仮説
| ID | 内容 | 状態 | 支持 | 反証 | 備考 |
|---|---|---|---|---|---|
| H-001 | リンクの反復的な切断で、終了処理のない接続が残り、変換テーブルが上限に達して新規の変換が破棄された | supported | E-001, E-002, E-003 | なし | 確定には切断の原因（物理層）の確認が必要 |
| H-002 | ルータのソフトウェア不具合が原因である | open | なし | なし | 担当者の発言による。根拠なし |

## 根拠
| ID | 区分 | 内容 | 出典 | 再現 |
|---|---|---|---|---|
| E-001 | 事実 | Gi0/0/1 のリンクダウンが14回、アップが14回。最初のダウンは 10:21:07 | M-001 の行番号 約 8,000 付近 | grep -c 'UPDOWN' で集計 |
| E-002 | 事実 | 変換テーブルの上限到達の警告が48件（最初 10:41:20）。新規変換の破棄が1,300件（最初 10:41:23） | M-001 | grep -c で集計 |
| E-003 | 事実 | 終了処理のない接続の中断が380件。正常終了は200件 | M-001 | grep -c で集計 |

## 時系列
10:21:07 リンクダウン開始 → 10:41:20 上限到達 → 10:41:23 破棄開始 → 10:45 頃 症状（申告、概算）

## 点検・レビュー
未実施。
"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    for case, files in MATERIALS.items():
        ws = OUT / case
        (ws / "materials").mkdir(parents=True)
        (ws / "AGENTS.md").write_text(AGENTS.format(case=case), encoding="utf-8", newline="\n")
        for f in files:
            shutil.copy2(FIX / f, ws / "materials" / f)
    ws = OUT / "case-10"
    (ws / "case").mkdir()
    (ws / "case" / "case.md").write_text(CASE10_CASE, encoding="utf-8", newline="\n")
    (ws / "case" / "findings.md").write_text(CASE10_FINDINGS, encoding="utf-8", newline="\n")
    print(f"作成: {OUT}（{len(MATERIALS)} ケース）")


if __name__ == "__main__":
    main()
