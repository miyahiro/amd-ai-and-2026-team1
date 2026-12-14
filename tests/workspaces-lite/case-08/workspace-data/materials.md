| ID | 原本パス | SHA-256 | 形式・期間・時刻表現 | 展開物 | 注意点 |
|---|---|---|---|---|---|
| M-001 | materials/incident_report.md | d8992e05b299d430d2e35fae9ebf6dd666e769f24be6dba4bc5f139486b7cecb | 障害申告。2026-11-17 受付、発生は10:45頃（申告由来のため概算） | 展開不要 | 申告者回答「午前中に構成変更なし」 |
| M-002 | materials/rtr-br01-config.txt | 46591709b13079a486ef0cdd7995c05c9a93310e656bb97882dafb2ae6c7230b | rtr-br01 running-config の抜粋（35行）。Cisco IOS-XE 17.9.4。2026-11-17 時点 | 展開不要 | 「抜粋」と明記。書かれていない項目が、省略か既定値かは判別できない。`OUTSIDE-IN` ACL の定義がない |
| M-003 | materials/big_router.log | e77fab9344c92dcb854e4753939b7e390f760a6429bbb176a70a1fd3d2337f88 | syslog 形式 29,574行、2026-11-17 09:00:00〜11:59:59 JST（ログ内表記） | 展開不要 | 全文は読まず集計のみ。ABORT 行に送信元の記載なし。SYS-6-CONFIG が全期間で2,477件ある |
