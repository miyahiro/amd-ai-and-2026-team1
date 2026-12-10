#!/usr/bin/env python3
"""案件記録の反映漏れを照合する。ファイルは読むだけで、何も書き換えない。

使い方: python3 reconcile.py [ワークスペースルート（既定はカレントディレクトリ）]
終了コード: 0 = 反映漏れなし / 1 = 反映漏れあり / 2 = 書式の誤りがあり照合が不完全
"""
import re
import sys
from datetime import datetime
from pathlib import Path

LIMIT = 50
EVIDENCE_ID = re.compile(r"E-\d{3}")
STAGES = {str(n) for n in range(1, 9)} | {"closed"}

errors = []


def read(path):
    if not path.is_file():
        return ""
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        errors.append(f"{path.as_posix()}: UTF-8 で読めない")
        return ""


def frontmatter_lines(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return lines[1:i]
    return None


def scalar(value):
    value = value.strip()
    if value[:1] in ('"', "'"):
        return value[1:].split(value[0], 1)[0]
    return value.split(" #", 1)[0].strip()


def field(text, key):
    for line in frontmatter_lines(text) or []:
        if line.startswith(f"{key}:"):
            return scalar(line[len(key) + 1:])
    return None


def parse_status(text):
    """status.md のフロントマターを読む。扱うのは templates.md の書式だけ。"""
    lines = frontmatter_lines(text)
    if lines is None:
        errors.append("case/status.md: フロントマターがない")
        return None
    data, requests, in_requests = {}, [], False
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace() and not line.startswith("-"):
            key, sep, value = line.partition(":")
            if not sep:
                errors.append(f"case/status.md: 読めない行: {line}")
                continue
            in_requests = key == "requests"
            data[key] = scalar(value)
            continue
        item = line.strip()
        if not in_requests:
            errors.append(f"case/status.md: 読めない行: {item}")
            continue
        if item.startswith("- "):
            requests.append({})
            item = item[2:]
        key, sep, value = item.partition(":")
        if not sep or not requests:
            errors.append(f"case/status.md: requests の読めない行: {item}")
            continue
        requests[-1][key] = scalar(value)

    for key in ("stage", "updated", "iteration", "requests"):
        if key not in data:
            errors.append(f"case/status.md: {key} がない")
    if "stage" in data and data["stage"] not in STAGES:
        errors.append(f"case/status.md: stage は 1〜8 か closed: {data['stage']}")
    if "iteration" in data and data["iteration"] not in {"0", "1", "2", "3"}:
        errors.append(f"case/status.md: iteration は 0〜3: {data['iteration']}")
    # requests を「なし」などと書くと、依頼がないものと誤って扱うため誤りにする
    if data.get("requests", "") not in ("", "[]"):
        errors.append("case/status.md: requests は [] か、1依頼1項目の一覧で書く")
    for number, request in enumerate(requests, 1):
        if not request.get("output"):
            errors.append(f"case/status.md: requests の{number}件目に output がない")
    data["requests"] = requests
    return data


def parse_time(value, where):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"{where}: ISO 8601 形式でない: {value!r}")
        return None
    if parsed.tzinfo is None:
        errors.append(f"{where}: タイムゾーンがない: {value}")
        return None
    return parsed


def unreferenced_evidence(root):
    referenced = set()
    for name in ("hypotheses.md", "timeline.md", "decisions.md"):
        referenced.update(EVIDENCE_ID.findall(read(root / "case" / name)))
    found = []
    for path in sorted((root / "case" / "evidence").glob("E-*.md")):
        match = EVIDENCE_ID.match(path.name)
        if match and match.group() not in referenced:
            found.append(match.group())
    return found


def stale_questions(root):
    found = []
    for path in sorted((root / "share" / "questions").glob("Q-*.md")):
        text = read(path)
        status = field(text, "status")
        if status not in ("draft", "open", "answered", "withdrawn"):
            errors.append(f"share/questions/{path.name}: status が不正: {status!r}")
            continue
        if status not in ("draft", "open"):
            continue
        section = re.search(r"^## 回答[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
        if section and section.group(1).replace("<利用者が記入>", "").strip():
            found.append(f"share/questions/{path.name}（status: {status}）")
    return found


def finished_requests(root, status):
    found = []
    for request in status["requests"] if status else []:
        output = request.get("output")
        if output and (root / output).exists():
            found.append(f"{output}（依頼先: {request.get('agent', '不明')}）")
    return found


def unrecorded_reviews(root):
    decisions = read(root / "case" / "decisions.md")
    paths = (p.relative_to(root).as_posix() for p in sorted((root / "work").glob("review-*.md")))
    return [p for p in paths if p not in decisions]


def newer_evidence(root, status):
    updated = None
    if status and status.get("updated"):
        updated = parse_time(status["updated"], "case/status.md の updated")
    found = []
    for path in sorted((root / "case" / "evidence").glob("E-*.md")):
        where = f"case/evidence/{path.name} の created"
        created = parse_time(field(read(path), "created") or "", where)
        if created and updated and created > updated:
            found.append(f"{path.stem}（created: {created.isoformat()}）")
    return found


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not (root / "case").is_dir():
        # 場所の誤りと新規案件を取り違えないよう、正常終了にしない
        print(f"case/ がない: {root.resolve()}（新規案件か、実行場所の誤り）")
        return 2

    status_path = root / "case" / "status.md"
    status = None
    if status_path.is_file():
        status = parse_status(read(status_path))
    else:
        errors.append("case/status.md がない")

    results = (
        ("根拠: どの正本からも参照されていない", unreferenced_evidence(root)),
        ("質問: 回答があるのに状態が進んでいない", stale_questions(root)),
        ("依頼: 進行中なのに出力がある", finished_requests(root, status)),
        ("レビュー: case/decisions.md に記録がない", unrecorded_reviews(root)),
        ("更新日時: case/status.md より新しい根拠", newer_evidence(root, status)),
    )
    total = 0
    for title, found in results:
        total += len(found)
        print(f"[{title}] {len(found)}件")
        for item in found[:LIMIT]:
            print(f"  - {item}")
        if len(found) > LIMIT:
            print(f"  - ほか{len(found) - LIMIT}件")
    if errors:
        print(f"[書式の誤り] {len(errors)}件")
        for item in errors[:LIMIT]:
            print(f"  - {item}")
        return 2
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
