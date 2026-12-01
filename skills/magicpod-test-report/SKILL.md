---
name: magicpod-test-report
description: Turns MagicPod test results into daily and weekly reports. It saves batch run results, test cases, health scores, and AI failure analysis from the MagicPod MCP Server as a record on your computer, then makes a summary image to post to Slack each business day, and a weekly summary image and dashboard (success rate, failed, flaky, and unresolved tests, health score breakdown). Mac only, needs Chrome or Edge. Use when asked, for example, "make a daily MagicPod report", "send last week's test status to Slack", or "make a test dashboard". To put one batch run into Excel or PDF, use magicpod-batch-run-excel instead. / MagicPod のテスト結果を、デイリーと週次のレポートにまとめる。MagicPod MCP サーバーから一括実行の結果・テストケース一覧・ヘルススコア・AI 失敗分析を取ってパソコンに記録としてため、そこから営業日ごとに Slack に送るサマリー画像と、週次のサマリー画像・ダッシュボード（成功率・失敗・不安定・要確認のテスト・ヘルススコアの内訳）を作る。Mac 専用（Chrome か Edge が必要）。「MagicPod のデイリーレポートを作って」「先週のテスト状況を Slack に送って」「テストのダッシュボードを作って」などで使う。一括実行1回分を Excel・PDF にするときは magicpod-batch-run-excel を使う。
license: MIT
---

# MagicPod テストレポート（デイリー・週次）

MagicPod のテスト結果を、毎日・毎週のレポートにする。MagicPod MCP サーバーから取ったデータをパソコンのフォルダに「記録」としてため、レポートはその記録から作る。
- **デイリー**：前回送ってから終わった一括実行の結果を、サマリー画像と短い文にして Slack に送る
- **週次**：先週1週間（日〜土）の結果を、Slack に送るサマリー画像1枚とダッシュボードにまとめる（プロジェクトは1回に1つ）

## 最初に必ず行うこと（毎回・この順番で。飛ばさない）
1. **MagicPod MCP サーバーにつながっているかを確かめる**：MagicPod MCP サーバー（リモート版）の `list_organizations` を呼ぶ。道具が見つからない・ログインを求められる・エラーになるときは、ここで止まる。「MagicPod MCP サーバーにつながっていません」と伝え、下の「対応環境」と `references/environment.md` にある追加・ログインのしかたを案内する。つながるまで次に進まない
2. **デイリーか週次かを確かめる**：頼まれた内容から分からないときは聞く（「毎日の」「昨日の」→デイリー、「先週の」「週次」「ダッシュボード」→週次）
3. **プロジェクトを選んでもらう**：`list_organizations` → `list_projects` で **MagicPod から取った一覧**を見せて、今回のプロジェクトを聞く（デイリーは複数・全部でもよい。週次は1つ）。記録がまだないプロジェクトには印を付ける。設定や前回の記録にプロジェクトがあっても、聞かずに始めない（「今回も 〇〇 でよいですか？」と確かめる）。定期タスクで自動で動かすときだけは、聞かずに設定のプロジェクトを使う（1 の接続の確認は、定期タスクでも行う）
4. **データは、この回に MagicPod MCP サーバーから取った実データだけを使う**：見本（`assets/samples/`）、テスト用の記録、前回の出力、ほかのフォルダのファイル、自分で作ったデータで代わりにしない。新しいパソコンや Windows で試すときも同じ（「まず見本で動かしてみる」はしない）。取れなかったときは、何が取れなかったかを伝えて止まる
   - レポートを作るプログラム（`daily.html`・`weekly.html`）は、選んだプロジェクトの記録が、この回に取り直されていない（最後の取り込みから6時間より前）と止まる。止まったら記録を取り直す。古い記録のまま作る方法を探さない
5. 最初の返事では、①Windows のパソコンなら「Mac 向けのため、一部正しく動かない可能性があります」の一言（下の「間違った結果を出さないために」）、②接続の結果（例「MagicPod MCP サーバーにつながりました（組織：〇〇）」）、③選んでもらうプロジェクトの一覧、を出す。この3つより前に、記録の更新・集計・ファイル作りを始めない

## 対応環境（使う前に確かめる）
| 項目 | Mac |
|---|---|
| 対応 | ○（動作を確認済み） |
| 最初から入っているもの（インストール不要） | bash・awk・sed（macOS の標準の機能） |
| **インストールが必要なもの** | **Google Chrome か Microsoft Edge**（どちらか1つ。集計と画像づくりに画面なしで使う）。Python などは要らない |
| 使う部品 | `scripts/run.sh`（試しは `--check`） |
| AI ツール | パソコンでコマンドを実行でき、スキルと MCP サーバーを使えるもの（Claude Code・ChatGPT の Codex・Antigravity。違いは `references/environment.md`） |
| MagicPod | リモート版の MagicPod MCP サーバー（`https://app.magicpod.com/mcp`）を追加してログイン（ヘルプ「[MagicPod MCPサーバーのセットアップ手順](https://support.magic-pod.com/hc/ja/articles/62605396709273)」）。従来の MCP サーバー（API トークンで動かすローカル版。`API-…` という名前の道具）はサポートが終了しているため対象外。組織で生成AI機能が有効になっていること。ChatGPT はプランによっては MagicPod MCP サーバーを使えない |
| あると便利なもの（任意） | Slack MCP サーバー（サマリー画像を自動で送るとき。なければ画像と文を受け取って自分で貼る） |
- Linux は試していない（対象外）

### 間違った結果を出さないために（必ず守る）
- **Windows のパソコンで使うときは、作業の最初に必ず伝える**：「このスキルは Mac 向けです。Windows では検証が終わっていないため、一部正しく動かない可能性があります。結果は MagicPod の画面と見比べてから使ってください」。伝えたうえで進めてよい。途中で動かないところがあれば、どの手順で何が起きたか（エラーの文をそのまま）を伝えて止まる（代わりのやり方を自分で作らない）
- コマンドが「文字コードが UTF-8 ではない」「文字化けがあります」「JSON として読めない」で止まったら、その結果は使わない。作業ファイルを UTF-8 で書き直して実行し直す。結果の数字や画像を自分で作って代わりにしない
- 取り込み（`ingest.html`）のあとは、`result.json` の `batch_runs`・`test_runs` の数が、MagicPod MCP サーバーから取った件数（`batch_runs.tsv`・`test_runs.tsv` の行数。`duplicates_removed` の分を除く）と同じか確かめる。合わないときは、記録の保存先に入れずに（`cp` しない）止まり、件数の違いを伝える
- 送る前・渡す前に、結果のファイル（デイリーは `result.json`、週次は `weekly.json`）のプロジェクト名・期間が頼まれたものと同じか、サマリー画像に文字化けがないかを見る。MagicPod で一括実行があったのに回数が 0 のときなど、おかしいと思ったら送らずに止まり、何がおかしいかを伝える

### 分かっている制限
- Mac 専用。Windows は対象外（検証が終わっていない。理由は `references/environment.md`）、Linux は試していない（対象外）
- 会社の設定で、ブラウザを画面なしで動かすことが禁止されていると使えない
- 要確認は、記録を取ったときの状態のまま残る（あとで MagicPod で承認・エラーにしても、前の記録は変わらない）
- デイリーの「送った」の記録は、直近20回分だけ持つ。20回続けてレポートに入れなかったプロジェクトは、次に入れたとき、`first_since` か最後の送信からの期間になる
- 週次のダッシュボードの claude.ai 版は Claude だけ。ほかの AI ツールでは HTML 版を使う
- Slack 以外（Teams など）へは自動で送れない（サマリー画像と文を受け取って、自分で貼る）
- HTML 版のダッシュボードは、ファイルを持っている人ならだれでも開ける（テストケース名を入れたくないときは「数字だけ」を選ぶ）

## 全体の流れ
**<このフォルダ>** は、この SKILL.md があるフォルダの**絶対パス**。部品はすべて `<このフォルダ>/scripts/` にある。コマンドにはいつも絶対パスで書く。

1. **記録をためる**：`references/collect.md` を読み、その手順で記録を最新にする（デイリー・週次のどちらでも毎回行う。初めてのプロジェクトは、ここで初回の取り込みをする）
2. **レポートを作る**
   - デイリー → `references/daily.md`
   - 週次 → `references/weekly.md`
3. 手順の途中で、AI ツールの違い・うまくいかないときの対処が必要になったら `references/environment.md` を読む

`references/daily.md`・`references/weekly.md` の中の「記録を最新にする」の手順は、上の1のこと。

## 必ず守ること
- MagicPod には何も書かない・実行しない（読み取りだけ）。書き込みは Slack への投稿と、claude.ai 版のダッシュボードの作成・データの差し替えだけ
- **記録・サマリー画像・ダッシュボード・スレッドの文は、`scripts/` の部品（`run.sh` と各 HTML）が書き出したものだけを使う**。JSON・HTML・画像・表・文の数字を自分で作ったり直したりしない。MagicPod MCP サーバーから直接データを取って集計もしない（数え方が変わり、数字が合わなくなる）
- **MagicPod から取れなかったデータを、前の出力・ほかのフォルダのファイル・推測で埋めない**。手順どおりに進めないとき（MCP サーバーにつながらない・コマンドが失敗した・ブラウザがないなど）は、どの手順で何が起きたか（エラーの文をそのまま）を伝えて止まる
- Slack への投稿・ダッシュボードの作成と更新は、送り先・書き込み先と内容を見せて、許可をもらってから行う（定期的に自動で動かす場合は、前もって許可をもらった送り先・ダッシュボードにだけ、確認なしで行ってよい）

## 設定（最初に1回、ユーザーに聞いて決める）
- 共通（組織名・プロジェクト・記録の保存先・使うブラウザ・初回にさかのぼる範囲）：`references/collect.md` の「設定」
- デイリー（送るサマリー画像・まとめた1枚の形・送り先・営業日・送る時刻）：`references/daily.md` の「設定」
- 週次（送り先・ダッシュボードに入れるデータの範囲・claude.ai 版のダッシュボード・送る時刻）：`references/weekly.md` の「設定」

設定は、AI ツールのメモや設定ファイルなど、次の回にも読める場所に残す。

## 見本（形を見せるためだけ。レポートには使わない）
`assets/samples/` に、架空の組織「サンプルテスト」の架空のデータで作った見本がある。
- `summary_table.png`・`summary_cards.png`：デイリーのまとめた1枚の2つの形（設定で選んでもらうときに見せる）
- `WebApp_full.html`・`WebApp_numbers.html`：週次の HTML 版のダッシュボード（全部入れる／数字だけ）
