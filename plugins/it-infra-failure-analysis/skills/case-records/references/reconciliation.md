# 反映漏れの照合方法

ワークスペースルートで実行する。どの確認も、ファイル名・ID・フロントマター・見出しだけを対象にし、出力件数に上限を付ける。根拠ファイルの本文や生ログは読まない。

## 根拠：参照されていない `E-xxx`

```bash
ls case/evidence/ | grep -oE '^E-[0-9]{3}' | sort -u > work/reconcile-evidence.txt
cat case/hypotheses.md case/timeline.md case/decisions.md 2>/dev/null \
  | grep -oE 'E-[0-9]{3}' | sort -u > work/reconcile-referenced.txt
comm -23 work/reconcile-evidence.txt work/reconcile-referenced.txt | head -50
```

出力された `E-xxx` が反映漏れである。各根拠の「事実」の見出し直下だけを読み、関係する仮説へ反映する。

## 質問：回答があるのに状態が進んでいない `Q-xxx`

```bash
for f in share/questions/Q-*.md; do
  status=$(grep -m1 -E '^status:' "$f" | awk '{print $2}')
  answer=$(awk '/^## 回答/{flag=1; next} /^## /{flag=0} flag' "$f" | grep -vE '^\s*$|<利用者が記入>' | head -1)
  if { [ "$status" = "draft" ] || [ "$status" = "open" ]; } && [ -n "$answer" ]; then
    echo "$f $status"
  fi
done | head -50
```

## 依頼：「進行中」なのに出力がある依頼

`case/status.md` の「進行中」に書かれた出力パスを1件ずつ確認する。出力ファイルがあれば、その依頼の戻り値が反映されていない可能性がある。出力の要約部分だけを読み、反映するか、不完全なら「保留」に記録する。

```bash
ls -l <進行中の依頼の出力パス> 2>/dev/null
```

## レビュー：判断に記録されていないレビュー結果

```bash
for f in work/review-*.md; do
  grep -qF "$f" case/decisions.md 2>/dev/null || echo "$f"
done | head -20
```

## 更新日時：`case/status.md` より新しい根拠

```bash
grep -m1 -E '更新日時' case/status.md
grep -h -m1 -E '^created:' case/evidence/E-*.md | sort | tail -1
```

最新の `created` が更新日時より新しければ、その時刻以降の根拠を「根拠」の照合結果と突き合わせる。

## 後片付け

照合用の一時ファイル（`work/reconcile-*.txt`）は再生成できるため、残しても消してもよい。照合の結果と反映した内容は `case/status.md` に記録する。
