---
name: magicpod-batch-run-excel
description: Puts the results of a MagicPod batch run into one Excel file and PDF, with a list of all test cases and, for each test case, the result, the steps as run, screenshots, and failures. It gets the data from the MagicPod MCP Server (steps come from the run log, so they match what was run even if the test case changed later), or reads the test report PDFs exported from the MagicPod screen (Enterprise plan, needs Python 3). Japanese or English. Mac only. An auto mode reports new batch runs once a day. Use when asked, for example, "export this batch run to Excel", "turn these test report PDFs into Excel", or "make a report of our batch runs every day". / MagicPod の一括実行の結果を、1つの Excel と PDF にまとめる（全テストケースの一覧と、テストケースごとの結果・実行したときの手順・画面キャプチャ・失敗の内容）。データは MagicPod MCP サーバーから取る（手順はテスト実行ログから作るため、実行後にテストケースを編集しても実行したときの手順が残る）か、MagicPod の画面から出力したテストレポートの PDF（エンタープライズプラン。Python 3 が必要）を読む。日本語・英語を選べる。Mac 専用。新しく終わった一括実行を毎日1回レポートにする「自動モード」もある。「一括実行の結果を Excel にして」「テストレポートの PDF を Excel にして」「一括実行の結果を毎日レポートにして」などで使う。
license: MIT
---

# 一括実行の結果を Excel・PDF にする

一括実行1回分を、1つの Excel（と、それを変換した PDF）にする。
- データの取り方は2つ。ふだんは **MagicPod MCP サーバーから取る**（このファイルの手順）。MagicPod の画面から出力した**テストレポートの PDF（zip）から作る**こともできる（`references/from-pdf.md`）
- 「一覧」シート：全テストケースの結果・時間・MagicPod へのリンク
- テストケースごとのシート：見出し（実行時間・URL）と「番号｜画面キャプチャ｜手順｜エラー」の表。失敗した手順の行は赤
- 手順は**テスト実行ログ（test_run_log）**から作る。ログには、実行した手順が番号付きで残る（例：`[3.2] click([お問い合わせ], {})`）。実行後にテストケースを編集しても、ログは変わらない。「ブラウザを開く」の行や、共有ステップの中の手順も入る
- 手順の文言・番号・並び方は、MagicPod の公式 PDF レポート（エンタープライズプラン）に合わせている

## 出力の言語

- ユーザーへの返事・質問・レポート・作るファイル・MagicPod などに書き込む文言（テストケース名・コメント・説明欄など）は、すべて**ユーザーの言語**で書く。ユーザーの言語は、ユーザーが書いたメッセージの言語で決める（英語で頼まれたら英語）。
- このファイル・references・テンプレートが日本語で書かれていても、それにつられて日本語で出さない。見出し・表の列名・決まった文言も、ユーザーの言語に訳して使う。
- ユーザーが言語を指定したときは、それに従う。MagicPod にすでにある名前（テストケース名・コマンド名・画面の表示など）を引くときは元の表記のまま書き、必要なら訳を添える。
- ヘルプセンターのリンクは、英語のユーザーには英語版（`/hc/en-us/articles/{ID}`）、日本語のユーザーには日本語版（`/hc/ja/articles/{ID}`）を案内する。

## テストレポートの PDF から作るとき
テストレポートの PDF・zip（`report_<プロジェクト>_batch_run_<番号>.zip` など）を渡されたとき、「テストレポートの PDF を Excel にして」と頼まれたときは、`references/from-pdf.md` を読んでその手順で作る。MagicPod MCP サーバーは使わないので、下の「最初に必ず行うこと」の1〜4と、このファイルの手順は行わない（Windows のパソコンなら、最初に「Mac 向けのため、一部正しく動かない可能性があります」と伝えることは同じ）。どちらから作るか分からないときは、ユーザーに聞く。

## 最初に必ず行うこと（毎回・この順番で。飛ばさない）
1. **MagicPod MCP サーバーにつながっているかを確かめる**：MagicPod MCP サーバー（リモート版）の `list_organizations` を呼ぶ。道具が見つからない・ログインを求められる・エラーになるときは、ここで止まる。「MagicPod MCP サーバーにつながっていません」と伝え、下の「対応環境」と `references/environment.md`（AI ツールごとの追加のしかた）にある追加・ログインのしかたを案内する。つながるまで次に進まない
2. **プロジェクトを選んでもらう**：`list_organizations` → `list_projects` で **MagicPod から取った一覧**を見せて、今回のプロジェクトを聞く。続けて、どの一括実行かを `list_batch_runs` で取った一覧から選んでもらう（URL や番号を言われたときも、その一括実行があるかを MCP で確かめる）。設定や前回の記録にプロジェクトがあっても、聞かずに始めない（「今回も 〇〇 でよいですか？」と確かめる）。定期タスクで自動で動かすときだけは、聞かずに設定のプロジェクトを使う（1 の接続の確認は、定期タスクでも行う）
3. **データは、この回に MagicPod MCP サーバーから取った実データだけを使う**：見本のデータ、テスト用の記録、前回の出力、ほかのフォルダのファイル、自分で作ったデータで代わりにしない。新しいパソコンや Windows で試すときも同じ（「まず見本で動かしてみる」はしない）。取れなかったときは、何が取れなかったかを伝えて止まる
4. 最初の返事では、①Windows のパソコンなら「Mac 向けのため、一部正しく動かない可能性があります」の一言（下の「間違った結果を出さないために」）、②接続の結果（例「MagicPod MCP サーバーにつながりました（組織：〇〇）」）、③選んでもらうプロジェクトの一覧、を出す。この3つより前に、記録の更新・集計・ファイル作りを始めない

## 対応環境（使う前に確かめる）
| 項目 | Mac |
|---|---|
| 対応 | ○（動作を確認済み） |
| 使う版 | **Python なし版**（基本）。Python 版も使える（ユーザーが指定したとき） |
| 最初から入っているもの（インストール不要） | Python なし版に要るもの：bash・awk・zip・curl・sips（画像を軽くする）（macOS の標準の機能） |
| **インストールが必要なもの** | **なし**（Python なし版）。Python 版を使うときだけ、Python 3 と openpyxl・Pillow（下の「準備」） |
| PDF にするとき | Google Chrome か Microsoft Edge（見つからないときは、PDF の代わりに HTML を残す。ブラウザで開いて印刷すれば PDF になる） |
| AI ツール | パソコンでコマンドを実行でき、スキルと MCP サーバーを使えるもの（Claude Code・ChatGPT の Codex・Antigravity。違いは `references/environment.md`） |
| MagicPod | リモート版の MagicPod MCP サーバー（`https://app.magicpod.com/mcp`）を追加してログイン（ヘルプ「[MagicPod MCPサーバーのセットアップ手順](https://support.magic-pod.com/hc/ja/articles/62605396709273)」）。従来の MCP サーバー（API トークンで動かすローカル版。`API-…` という名前の道具）はサポートが終了しているため対象外。組織で生成AI機能が有効になっていること。ChatGPT はプランによっては MagicPod MCP サーバーを使えない |
| テストレポートの PDF から作るとき | Python 3 と PyMuPDF・openpyxl・Pillow が要る（`references/from-pdf.md` の「準備」）。MagicPod MCP サーバーは要らない |
- Linux は試していない（対象外）

### AI ツールごとの違い
AI ツール（Claude Code・ChatGPT の Codex・Antigravity）ごとの違い（MCP サーバーの追加のしかた、画像の受け取り、サンドボックスの中での PDF、道具が断られるとき）は `references/environment.md` を読む。

### 間違った結果を出さないために（必ず守る）
- **Windows のパソコンで使うときは、作業の最初に必ず伝える**：「このスキルは Mac 向けです。Windows では検証が終わっていないため、一部正しく動かない可能性があります。結果は MagicPod の画面と見比べてから使ってください」。伝えたうえで進めてよい。途中で動かないところがあれば、どの手順で何が起きたか（エラーの文をそのまま）を伝えて止まる（代わりのやり方を自分で作らない）
- 作業ファイル（`.tsv`・`.json`・`.txt`）は **UTF-8（BOM なし）**で書く
- コマンドが「文字コードが UTF-8 ではない」「文字化けがあります」「JSON として読めない」で止まったら、その結果は使わない。作業ファイルを UTF-8 で書き直して実行し直す。結果の数字や画像を自分で作って代わりにしない
- 渡す前に、出力のテストケースの数が `runs.json` の行の数（データパターンごと。実行ログが無くて飛ばした分を除く）と同じか確かめる。合わないときは渡さずに止まり、違いを伝える

### 分かっている制限
- Windows は対象外（検証が終わっていない。`references/environment.md`）。Linux は試していない（対象外）
- 引数のある共有ステップの引数名（例 `ClickTarget: Home`）は、`cases/<キー>.steps.json` に `params`・`step_param_names` が入っているときだけ出る（無いときは値 `Home` だけ）
- 言い換えの表にないコマンドは、`コマンド <コマンド名>：<引数>`（英語は `<words>: <引数>`）の形で出る。手順5で正しい文言に直せる
- AI による要約は出さない（テストレポートの PDF から作るときは、PDF に書かれた要約が入る）
- 画面キャプチャのダウンロード URL は10分で切れる（テスト実行ごとに取ってすぐ保存する）

## 前提
- MagicPod MCP サーバー（リモート版 `https://app.magicpod.com/mcp`）が接続されていること
- MagicPod には何も書き込まない・実行しない（読み取りのみ）
- **レポートは、その回に MagicPod から取ったデータだけで作る**。取れなかったデータを、前の作業フォルダ・ほかのフォルダのファイル・推測で埋めない。取れなかったときは、何が取れなかったかを伝えて止まる
- Excel の組み立て（手順5・6）には、Python なし版（Mac の基本）と Python 版（ユーザーが指定したとき）の2通りがある。最初に、下の「どちらの版で作るか」で決める

### 動く環境（版ごと）
Python なし版は bash・awk・zip・curl（OS に最初から入っている）だけで動き、手順の言い換えを AI が行う。Python 版は Python 3 と openpyxl・Pillow が要り、手順の言い換えをスクリプトの表で行う。PDF にするには、どちらも Chrome か Edge が要る。詳しい違いは `references/environment.md`。

## どちらの版で作るか（最初に1回）
1. **Mac は Python なし版**で作る（インストール不要。`references/no-python.md` の手順）。Python が入っているかは確かめなくてよい
2. ユーザーが Python 版を指定したら（Mac でも）、Python 版で作る。手順2で取った実行ログの**手順の合計が 100 を超える**ときは、Python 版のほうが使用量が少ない（Python なし版は、AI が1手順あたり約100〜130トークンを書く）。Mac で Python 版の準備がすでにできていれば（`~/.magicpod-excel/bin/python -c "import openpyxl, PIL"` が通れば）、どちらで作るかを聞く。準備ができていなければ、聞かずに Python なし版で作る

## 準備（Python 版を使うときだけ・初回だけ）
ライブラリの版は、動作を確かめた版に固定する（Python 3.13・openpyxl 3.1.5・Pillow 13.0.0）。

Mac：
```bash
python3 -m venv ~/.magicpod-excel && ~/.magicpod-excel/bin/pip install -q "openpyxl==3.1.5" "pillow==13.0.0"
```
以後、スクリプトは `~/.magicpod-excel/bin/python -I <このフォルダ>/scripts/<スクリプト>` で動かす。

- インストールで `AssertionError` などが出て止まるとき（サンドボックスの中や、新しい Python で起きることがある）は、`pip install` に `--no-compile` を付けて入れ直す

## 最初に聞くこと
**2〜4（言語・形式・保存先）は、初めて使うときに必ずユーザーに聞く。AI が決めない**。2回目からは、前回の答えを見せて「今回も同じでよいか」を確かめる。
1. **どの一括実行か**：URL（`https://app.magicpod.com/<組織>/<プロジェクト>/batch-run/<番号>/`）か、組織・プロジェクト・番号。「昨日の分」などと言われたら、`list_batch_runs` で日時から探し、番号を伝えて確かめる
2. **言語**：日本語 / 英語（手順の文言と Excel の見出しが、その言語になる）。ユーザーの言語のほうを先に出して勧める
3. **形式**：Excel と PDF の両方 / Excel だけ / PDF だけ
4. **保存先**：保存するフォルダ（候補を出すのはよいが、ユーザーが選ぶ）
5. **自動モードにするか**（下の「自動モード」と `references/auto-mode.md`）。聞かれなければ手動（今回の1回だけ）

## 手順（一括実行1回分）
作業フォルダ W：一時フォルダに `batch_<番号>/` を作り、その中に `cases/`・`logs/`・`img/` を作る。実行パターン（ブラウザ・端末）が複数あるときは、パターンごとに `batch_<番号>_<パターンの番号>/` を分けて作る（同じフォルダに混ぜると上書きになる）。

**キー**：テスト実行ごとの作業ファイルの名前。`<テストケース番号>-<テスト実行番号>`（例 `4-120`）。データ駆動のテストは、データパターンごとに `<テストケース番号>-<テスト実行番号>-p<データパターン番号>`（例 `4-120-p2`）。テストケース番号だけにすると、データパターン同士で上書きし合うので使わない

1. **テスト実行の一覧**：`list_batch_run_test_runs`。結果を `W/runs.json` に次の形で書く（値は返ってきたまま）：
   `{"org", "project", "batch_run_number", "browser", "runs": [{"batch_run_order", "test_case_number", "test_case_name", "test_case_run_number", "status_name", "start_datetime", "end_datetime", "data_pattern_number"}]}`
   - `browser`：一覧のグループの見出し（`Browser: Chrome 157` など。モバイルは端末の名前）。Excel の一覧の2行目と、ファイル名に入る
   - 実行パターンが複数ある（クロス一括実行。一覧がグループに分かれて返る）ときは、パターンごとに別のレポートにする（作業フォルダ・runs.json もパターンごとに分ける）
   - データ駆動のテスト（`data_pattern_result` に中身があるもの）は、データパターンごとに1行にして `data_pattern_number` を付ける。結果・開始・終了は、そのデータパターンの値にする（パターンごとの値が無いときは、テスト実行の値のまま）。データ駆動でないテストは `data_pattern_number` を付けない
   - `status_name` が running のものがあれば、終わってから作るか聞く
2. **実行したときの手順**：テスト実行ごとに `get_test_run`（include=[{"kind": "log_search", "log_type": "test_run_log", "pattern": "\\[\\d+(\\.\\d+)*\\]"}, {"kind": "steps"}]）
   - log_search（実行ログ）：返ってきた行の `content` を、そのまま1行ずつ `W/logs/<キー>.log` に書く
     - 繰り返しで同じ番号が何度も出たら、そのまま全部書く（繰り返しの行の `(2)` のような回数も消さない。Excel では「繰り返し 2」の印になる）
     - 失敗したテストは、失敗した手順でログが終わる（その先の手順は実行されていないため）
   - steps（実行したときのテストケース）：各手順の `command`・`step_number`・`disabled`・`just_under_else_parts`・`step_param_names`（この3つはあるときだけ）を、`W/cases/<キー>.steps.json` に `[{"command", "step_number", "disabled", "just_under_else_parts", "step_param_names", "params"}]` の形で書く。`params` は、`command` が `shared_step` の行と、`step_param_names` のある行（共有ステップの中で引数を使う手順）にだけ、MCP の値のまま入れる（ほかの行には入れない）。`just_under_else_parts` は「または、〜の場合」の行の印。`step_param_names` と共有ステップの `params.args` から、公式 PDF と同じ引数名（例 `ClickTarget: Home`）を出す
     - ログに出ない行（条件分岐終わり・繰り返し終わり・その他の場合）を補うためだけに使う。「その他の場合」の command は `else` か `otherwise` で返る（どちらでもよい。返ってきたまま書く）。steps には、実行しなかった分岐の手順や無効（`disabled`）の手順も入るため、どの手順を実行したかはログで判断する
   - データ駆動のテストは `data_pattern_number` を付けて、パターンごとに取り、パターンごとのキー（`…-p<番号>`）で書く。3・4 も同じ
3. **失敗の内容**：status が failed のテスト実行だけ `get_test_run`（include=[{"kind": "result"}]）。`failed_lines` の `step_number` と `message` を、`W/cases/<キー>.json` に `{"failed": [{"step_number", "message"}]}` の形で書く。失敗が無いテストケースは `{"failed": []}`
   - このとき**失敗した画面の画像**も一緒に返る。出力の `[Image: source: <パス>]` のファイルを `W/img/<キー>_<失敗した手順番号>.<拡張子>` に移す
     - 画像がファイルとして渡されない AI ツール（`[Image: source: …]` が出ない）では、失敗した手順の番号も 4 の URL での取得に入れて取る。それでも取れなければ、その手順は `shots.tsv` に ERR と書き、キャプチャなしになったことを最後に伝える（ほかの画像で埋めない）
4. **画面キャプチャ（URL で一括取得）**：テスト実行ごとに `get_test_run`（include=[{"kind": "screenshots", "step_numbers": [<番号>…], "delivery": "url"}]）。1回の呼び出しで、頼んだ番号ぶんのダウンロード URL がまとめて返る（画像は会話を通らない）
   - 頼む番号：2 の**ログに出た番号だけ**。0、共有ステップの行（`sharedStep:`）の番号、失敗した手順（3 で取得済み）は除く。steps にだけある番号（条件分岐終わり・実行しなかった分岐の手順など）を混ぜると、その呼び出し全体がエラー（`Step number … does not exist`）になる
   - 返った `url` は、すぐに curl で `W/img/<キー>_<手順番号>.<拡張子>` に保存する（**有効期限は10分**。テスト実行が多いときは、1つのテスト実行の URL を取ったらすぐ保存してから次へ進む）
   - 記録：`W/shots.tsv` に1行ずつ `<キー>\t<手順番号>\t<img/ファイル名 | - | ERR>`
     - `url` が null の手順（コメント行など、キャプチャの無い手順）は「-」
     - 保存に失敗した手順は、URL を取り直して1回だけ試し、だめなら ERR
     - 最後に、3 で保存した失敗の画像の行を書き足す
   - URL で取れないとき（`delivery` に対応していない MCP サーバーなど）は、`references/screenshot-fallback.md` の指示で取る
   - **Python なし版のときは、ここから先（5・6）を `references/no-python.md` の手順で行う**（report.tsv を書いて build_report.sh を動かす）。7・8 は同じ
5. **Excel を作る**：
   `~/.magicpod-excel/bin/python -I <このフォルダ>/scripts/from_mcp.py W <保存先>/<プロジェクト名>_batch-run_<番号>_<ja|en>.xlsx <ja|en>`
   - 実行パターンが複数あるときは、ファイル名にブラウザ・端末を入れる：`<プロジェクト名>_batch-run_<番号>_<ブラウザ・端末>_<ja|en>.xlsx`（例 `Proj_batch-run_488_Firefox-140_ja.xlsx`。空白や `/` は `-` にする）。入れないと、2つ目のパターンが1つ目を上書きする
   - データ駆動のテストは、データパターンごとに別のシートになる（一覧の No は「2-1」「2-2」、名前の後ろに「（データパターン 1）」）
   - 最後に「表にないコマンド」が出たら、ヘルプセンターの「コマンド一覧」（https://support.magic-pod.com/hc/ja/articles/4409927190425 。MagicPod MCP サーバーの `find_help_center_article`（article_id は文字列の "4409927190425"、locale は "ja"）で読める。とても長いので、表の1列目のコマンド名だけを拾う）の名前に当てはめて、そのテスト実行の `cases/<キー>.json`（キーは上の「キー」。例 `4-120`、データ駆動は `4-120-p2`。ファイルが無ければ `{"failed": []}` で作る）の `step_text` に `{"<手順番号>": "文言"}` で入れ、作り直す。当てはまる名前が見つからないときは、出力の読める形（`コマンド <コマンド名>：<引数>`）のまま残し、ユーザーに伝える（推測で訳さない）
6. **PDF にする**（PDF を選んだとき）：
   `~/.magicpod-excel/bin/python -I <このフォルダ>/scripts/xlsx_to_pdf.py <5 の .xlsx> <同じ名前の .pdf>`
   - A4 横。シートごとにページが分かれる。色・リンク・キャプチャもそのまま入る。PDF だけでよいときは、作ったあと Excel を消す
   - Chrome・Edge が見つからないと、PDF の代わりに `<同じ名前>.html` ができる（終了コード 2）。そのときは、HTML をブラウザで開いて印刷すれば PDF になるとユーザーに伝える
7. **確認**：出力の件数（テストケース数・手順数・PDF のページ数）を伝え、ファイルを開くか聞く。`shots.tsv` に ERR があれば、その手順はキャプチャなしになったと伝える。「実行ログが無いため入れていません」と出たテスト実行（中断・要確認のものに多い）があれば、その名前も伝える
8. **後片付け**：作業フォルダ W を消す

## 手順の見せ方
ログのコマンド名を、MagicPod の画面・公式 PDF レポートと同じ文言に言い換える（scripts/from_mcp.py の表 `WORDS`。Python なし版は `references/no-python.md` の表）。今入っているもの：
ブラウザを開く／遷移／クリック／UI要素が表示されているか確認／テキスト入力／変数に値を保存／UI要素の値が一致するか確認／新しいタブ・ウィンドウを選択／Web APIコール／UI要素が存在する場合／変数が値を含む場合／AIで確認／共有ステップ／コメント（`//`）／空行／固定値を保存／変数の値が一致するまで繰り返す／四則演算／ログ出力／変数の値が一致するか確認
- 表に無いコマンドは、手順5 のやり方で言い換える。よく出てくるものは、scripts/from_mcp.py の `WORDS` と `references/no-python.md` の表の両方に足す（2つの版で文言をそろえる）
- **条件分岐**：行の先頭に「条件分岐」と入れる。条件の結果（条件が満たされました等）は公式 PDF に無いため出さない。「条件分岐終わり」「その他の場合」の行はログに出ないため、手順2 の steps（`statement_end`・`else`）から補う
  - 「条件分岐終わり」は、条件分岐の行が実行されたときに出す
  - 「その他の場合」は、その中の手順が実行されたときだけ出す
  - 実行しなかった側の分岐の手順は出さない（公式 PDF と同じ）。分岐の中の字下げは出さない
- **繰り返し**：ログでは繰り返しの行が `[26] (2) repeatUntilEqualsVariable(…)` のように回数付きで出て、中の手順も回数分出る。Excel では、番号はそのまま（26・27・28 が回数分並ぶ）、繰り返しの行の先頭に「繰り返し 1」「繰り返し 2」…と入れる。「繰り返し終わり」の行は steps から補い、最後の回のあとに1行だけ出す
- **共有ステップ**：行は「共有ステップ」と改行して名前。共有ステップの行そのもののキャプチャは MCP で取れないため、中の最後の手順の画像を付ける（公式 PDF と同じ）
- **「失敗しても続ける」の手順**：失敗の行が赤くなり、エラーも入る。その後の手順もそのまま並ぶ
- **画像の大きさ**：横長（ブラウザ）は幅 360px。縦長（スマホの画面）は、Excel の行の高さの上限（409pt）に収まるよう、高さ 530px に合わせて縮める。画像はセルの上・左から 4px 内側に置き、罫線に重ねない（scripts/report_xlsx.py の `IMG_WIDTH_PX`・`IMG_MAX_HEIGHT_PX`・`IMG_PAD_PX`）

## 自動モード（毎日1回、新しく終わった一括実行をレポートにする）
組織・プロジェクト・言語・形式・保存先を一度設定しておき、毎日1回、前回の続きから新しく終わった一括実行をレポートにする。ユーザーが自動モードを選んだとき、または自動モードで呼ばれたときは、`references/auto-mode.md` を読んでその手順で行う。

## 気をつけること
- ChatGPT で、`get_test_run` の項目（`include` の `steps`・`screenshots` の `delivery: "url"` など）が断られる・道具が見つからないときは、ChatGPT が古い道具の情報のままのことがある。ワークスペースの Admin・Owner に MagicPod のツール一覧を更新してもらうよう伝えて止まる（取れないまま作り続けない。ヘルプ「MagicPod MCPサーバーのセットアップ手順」のトラブルシューティング）
- PDF にするとき、AI ツールのサンドボックスの中ではブラウザが途中で落ちることがある。そのときは `xlsx_to_pdf.py` が HTML を残して「追加の権限で実行し直す」と出すので、追加の権限で同じコマンドをもう一度実行する（権限の確認が出たらユーザーに許可をもらう）
- 手順・キャプチャ・結果・エラーは、すべて実行したときのもの
- 実行ログの形式は公開の仕様ではないため、MagicPod の更新で変わることがある。手順がうまく出ないときは、ログを読んで確かめる
- 使用量の目安：キャプチャは URL で取るため、会話を通る画像は失敗した手順の画像（失敗1件につき1枚）だけ。URL で取れず1枚ずつ受け取るときは、手順50個で約13万トークン・約2〜3分かかるので、先に伝える
- ファイルの大きさの目安：キャプチャ1枚あたり約18KB（100件・1,200手順で約20MB）。画像の解像度・画質は scripts/report_xlsx.py の `IMG_SCALE`・`IMG_QUALITY` で変えられる
- レポートにはテストケース名・入力値・画面が入る。共有してよい相手かどうかは、利用者自身が判断する
