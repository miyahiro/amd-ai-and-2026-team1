#!/usr/bin/env python3
"""QA-1: エージェント定義ファイル（plugins/it-infra-failure-analysis/agents/*.md）の静的チェック。

05-subagent-creation-plan.md §4.2 のチェックリストを機械検査する:
- 1-1 必須構造（frontmatter の name/description/role/skills/writes）
- 1-2 参照スキルの実在確認（skills/<name>/SKILL.md）
- 1-3 戻り値形式の明記（要約 + 根拠 ID + パス。生データ返却禁止）
- 1-4 権限の明記（materials/ 読み取り専用、case/ 正本更新の制限）
- 1-5 出力先フォルダが設計書 §6.1 の構成と一致（workspaces の既知フォルダ名のみ）
- 1-6 機密パターン掃除（実在風の IP・メール。RFC5737/プライベートは許可）
- 1-7 文字コード UTF-8 (BOM なし)、LF、行数上限 200
- 1-8 tools の指定（指定がないとサブエージェントはコマンドもファイル操作も使えない。
  委譲は統括役だけが行うため task_tool_set は不可）
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT / "plugins" / "it-infra-failure-analysis"
AGENTS_DIR = PLUGIN_DIR / "agents"
SKILLS_DIR = PLUGIN_DIR / "skills"

# workspaces の既知フォルダ（設計書 §6.1）
KNOWN_DIRS = {
    "materials", "workspace-data", "case", "programs", "work",
    "knowledge", "scratchpads", "share",
    "manifest.md", "inventory.md", "extracted", "normalized",
    "evidence", "questions", "conversation", "deliverables", "report",
    "AGENTS.md", "case.md", "status.md", "hypotheses.md", "timeline.md",
    "decisions.md", "README.md", "tests", "lib", "summary.md",
}

# 許可される IP（RFC5737 文書用 + RFC1918 プライベート + 127.0.0.1）
ALLOWED_IP = re.compile(
    r"^(10\.|127\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|"
    r"192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|0\.0\.0\.0)"
)
IP_PATTERN = re.compile(r"\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})\b")
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
# noreply の GitHub 連名は許可（例示として一般的）
NOREPLY_OK = re.compile(r"^\d*\+?[A-Za-z0-9-]+@users\.noreply\.github\.com$")

REQUIRED_FRONTMATTER = ["name", "description"]
# role/skills/writes は frontmatter か本文のどちらかにあればよい（2 形式対応）
CHECK_ANYWHERE = ["role", "skills", "writes"]


def check_agent(path: Path):
    errors, warnings = [], []
    name = path.stem

    raw = path.read_bytes()
    # 1-7 文字コード
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("1-7: BOM 付き UTF-8 は不可")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        errors.append(f"1-7: UTF-8 でない ({e})")
        return errors, warnings
    if "\r" in text:
        errors.append("1-7: CR を含む（LF のみにすること）")
    lines = text.split("\n")
    if len(lines) > 200:
        errors.append(f"1-7: 行数 {len(lines)} が上限 200 を超過")

    # frontmatter
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        errors.append("1-1: frontmatter が無い")
        return errors, warnings
    fm_text = m.group(1)
    body = text[m.end():]
    for key in REQUIRED_FRONTMATTER:
        if not re.search(rf"^{key}:", fm_text, re.MULTILINE):
            errors.append(f"1-1: frontmatter に {key} が無い")
    # role/skills/writes は本文記載（「## 役割の範囲」「## 使うスキル」「## 権限」等）でもよい
    for key in CHECK_ANYWHERE:
        in_fm = bool(re.search(rf"^{key}:", fm_text, re.MULTILINE))
        in_body = bool(re.search(r"^#{1,3} [^\n]*(役割|使うスキル|使用するスキル|権限|返却する|書き込み)", body, re.MULTILINE))
        if not in_fm and not in_body:
            errors.append(f"1-1: {key} 相当の記載が frontmatter にも本文にも無い")

    # 1-2 参照スキルの実在
    skills_block = re.search(r"^skills:\n((?:  - .+\n)+)", fm_text, re.MULTILINE)
    if skills_block:
        skill_names = [l.strip().lstrip("- ").strip() for l in skills_block.group(1).splitlines()]
    else:
        # インライン形式（skills: [a, b]）、または本文の「使うスキル」列挙から抽出
        inline = re.search(r"^skills:\s*\[(.+)\]", fm_text, re.MULTILINE)
        if inline:
            skill_names = [x.strip() for x in inline.group(1).split(",")]
        else:
            body_skills = re.search(
                r"^#{1,3} [^\n]*(使うスキル|使用するスキル)\s*\n((?:\d+\.\s+[^\n]*\n)+)",
                body, re.MULTILINE)
            if body_skills:
                skill_names = re.findall(r"[`']([a-z][a-z0-9-]+)[`']", body_skills.group(2))
            else:
                skill_names = []
    for s in skill_names:
        if not (SKILLS_DIR / s / "SKILL.md").exists():
            errors.append(f"1-2: 参照スキル '{s}' が存在しない")

    # 1-3 戻り値形式
    if not re.search(r"要約.*根拠.*出力", body, re.DOTALL) and "戻り値" not in body:
        errors.append("1-3: 戻り値の書式（要約+根拠ID+パス）が定義されていない")
    if not re.search(r"(含めない|含め.*せず|返さ)", body):
        errors.append("1-3: 生データ・長い出力を戻り値に含めない旨が明記されていない")

    # 1-4 権限
    if not re.search(r"materials/", body + fm_text) or "読み取り専用" not in (body + fm_text):
        errors.append("1-4: materials/ 読み取り専用が明記されていない")
    if not re.search(r"case/", body + fm_text):
        warnings.append("1-4: case/ の取り扱い（正本更新の可否）の明記を推奨")
    elif re.search(r"case/(?!evidence)", body + fm_text) and not re.search(r"更新(しません|しない)", body + fm_text):
        # case/ への言及があるのに「更新しない」の誓約がない
        errors.append("1-4: case/ 正本の更新禁止が明記されていない")

    # 1-8 ツール
    tools_block = re.search(r"^tools:\n((?:  - .+\n)+)", fm_text + "\n", re.MULTILINE)
    inline_tools = re.search(r"^tools:\s*\[(.+)\]", fm_text, re.MULTILINE)
    if tools_block:
        tool_names = [l.strip().lstrip("- ").strip() for l in tools_block.group(1).splitlines()]
    elif inline_tools:
        tool_names = [x.strip() for x in inline_tools.group(1).split(",")]
    else:
        tool_names = []
    if not tool_names:
        errors.append("1-8: tools が指定されていない")
    if "task_tool_set" in tool_names:
        errors.append("1-8: 委譲は統括役だけが行うため、task_tool_set は指定できない")

    # 1-5 出力先フォルダ
    writes_block = re.search(r"^writes:\n((?:  - .+\n)+)", fm_text, re.MULTILINE)
    write_targets = []
    if writes_block:
        write_targets = [l.strip().lstrip("- ").strip() for l in writes_block.group(1).splitlines()]
    else:
        inline = re.search(r"^writes:\s*\[(.+)\]", fm_text, re.MULTILINE)
        if inline:
            write_targets = [x.strip() for x in inline.group(1).split(",")]
    for w in write_targets:
        top = w.strip("/").split("/")[0]
        if top not in KNOWN_DIRS:
            errors.append(f"1-5: 出力先 '{w}' は設計書 §6.1 の既知フォルダではない")

    # 1-6 機密パターン
    for ip in IP_PATTERN.findall(body):
        if not ALLOWED_IP.match(ip):
            errors.append(f"1-6: 実在風の IP アドレス '{ip}'")
    for em in EMAIL_PATTERN.findall(body):
        if not NOREPLY_OK.match(em):
            errors.append(f"1-6: メールアドレス '{em}'")

    return errors, warnings


def main():
    global AGENTS_DIR, SKILLS_DIR
    ap = argparse.ArgumentParser(description="QA-1 エージェント定義の静的チェック")
    ap.add_argument("--agents-dir", help="エージェント定義ディレクトリ（既定: プラグインの agents/）")
    ap.add_argument("--skills-dir", help="スキルディレクトリ（既定: プラグインの skills/）")
    args = ap.parse_args()
    if args.agents_dir:
        AGENTS_DIR = Path(args.agents_dir).resolve()
    if args.skills_dir:
        SKILLS_DIR = Path(args.skills_dir).resolve()

    if not AGENTS_DIR.exists():
        print(f"対象ディレクトリが無い: {AGENTS_DIR}")
        return 1
    agents = sorted(AGENTS_DIR.glob("*.md"))
    if not agents:
        print(f"エージェント定義が無い: {AGENTS_DIR}")
        return 1

    print(f"対象: {AGENTS_DIR}（{len(agents)} エージェント）")
    print(f"スキル参照先: {SKILLS_DIR}")
    total_err, total_warn = 0, 0
    for path in agents:
        errors, warnings = check_agent(path)
        for e in errors:
            print(f"  [誤] {path.stem}: {e}")
        for w in warnings:
            print(f"  [警告] {path.stem}: {w}")
        total_err += len(errors)
        total_warn += len(warnings)
    print(f"- 誤り: {total_err} 件 / 警告: {total_warn} 件")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
