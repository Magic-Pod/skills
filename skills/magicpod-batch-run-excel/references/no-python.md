# Python なしで Excel・PDF を作る

SKILL.md の手順5・6を、Python の代わりにこのやり方で行う。手順1〜4（実行ログ・実行したときのテストケース（steps）・失敗の内容・画面キャプチャの取得）は同じ。

- 対応：Mac だけ（Windows は対象外。SKILL.md の「対応環境」）
- 使うもの：bash・awk・zip（無ければ tar）・curl。いずれも Mac に最初から入っている
- PDF：Chrome か Edge。どちらも見つからないときは HTML を残すので、ブラウザで開いて印刷すれば PDF になる
- 画像：Excel では、横長は幅 360px、縦長（スマホの画面）は高さ 530px に合わせて行に収め、セルの上・左から 4px 内側に置く（Python 版と同じ）。`sips`（Mac に最初から入っている）で JPEG にして軽くする
- Python 版との違い：ログを画面の文言にする言い換えを、スクリプトではなく **AI が行う**（下の「言い換えの表」）。AI が書くのは `report.tsv` 1つだけ
- 画像は Excel で開くと表示される。プレビュー機能（Quick Look など）では、キャプチャが表示されないことがある（ファイルの問題ではない）

## 手順
5. **report.tsv を書く**：作業フォルダ W に `report.tsv` を書く（形は下）。手順1の一覧・手順2のログと steps・手順3の失敗・`shots.tsv` から作る。Python 版の `runs.json`・`logs/`・`cases/` は作らなくてよい
6. **組み立てる**：
   `bash <このフォルダ>/scripts/no-python/build_report.sh W/report.tsv --xlsx <保存先>/<プロジェクト名>_batch-run_<番号>_<ja|en>.xlsx --pdf <同じ名前>.pdf`
   - 実行パターン（ブラウザ・端末）が複数あるときは、パターンごとに report.tsv を作り、ファイル名にブラウザ・端末を入れる（SKILL.md の手順5と同じ）
   - Excel だけ／PDF だけのときは、片方だけ付ける。PDF だけのときは、エラーの全文が PDF に入る（Excel があるときは1行目だけ）
   - 最後に「4 test cases, 54 steps, 49 images」のように数が出る（images は画像を置いた行の数）。ステップ数が report.tsv の step の行数と合うか見る

- 「その他の場合」は、steps の command が `else` でも `otherwise` でも同じに扱う
- 開始・終了の日時は、末尾が `Z`（UTC）でも読み、日本時間にして書く。値が無いときは空にする
- 実行ログが無いテスト実行（中断・要確認のものに多い）は、case を書かずに飛ばし、最後にユーザーに伝える

## report.tsv の書き方
1行に1つ。項目はタブ区切り。項目の中の改行は `\n`（2文字）で書く。タブは使わない。行の順番：meta → （case → step…）をテストケースの数だけ、一括実行の順に。

| 行 | 項目（タブ区切り） |
|---|---|
| `meta` | `lang`・`org`・`project`・`batch`・`created` の5行と、実行パターンが複数あるときは `browser`（ブラウザ・端末。一覧の2行目に出る）。例：`meta	lang	ja`。created は今の日時（例：`2026-01-15 09:30`） |
| `case` | 順番（batch_run_order）・テストケース番号・シート名・テストケース名・結果・開始・終了・所要時間・URL |
| `step` | 手順番号・印・画像・文言・エラー |

- **結果**：`ok`（succeeded）・`failed`・`aborted`・`unresolved`（画面の「要確認」）・`running`
- **開始・終了**：日本時間。日本語は `2026年01月15日 09:30:15`、英語は `2026-01-15 09:30:15`
- **所要時間**：終了−開始の秒（小数は切り捨て）を `00:03:33` の形に
- **URL**：`https://app.magicpod.com/<組織>/<プロジェクト>/batch-run/<一括実行の番号>/<順番>/`（データ駆動でも、データパターンの番号は付けない）
- **データ駆動のテスト**：データパターンごとに case を1つずつ書く（手順1の runs.json と同じ）。順番は `<順番>-<データパターン番号>`（例 `2-1`）、テストケース名の後ろに `（データパターン 1）`（英語は ` (Data pattern 1)`）を付ける。画像はパターンごとのキー（`img/<キー>_<手順番号>`）を使う
- **シート名**：`<順番>_<テストケース名>` を31文字までに切る（データ駆動は `<順番>-<データパターン番号>_<テストケース名>`）。`[ ] * ? / \ : '` は `_` にする。同じ名前ができたら、28文字に切って `_2`、`_3` を付ける
- **印**（組み合わせてよい。例：`cf`）：`o`＝ブラウザを開く（番号を出さない）・`b`＝空行・`c`＝コメント・`s`＝共有ステップ・`f`＝失敗した手順。どれでもなければ空
- **画像**：`img/<ファイル名>`（report.tsv からの相対パス）。無ければ `-`
  - 共有ステップの行には、その中の最後の手順と同じ画像を付ける（例：3 の行に 3.3 の画像）
  - 繰り返しで同じ番号が何度も出たら、どの回の行にも同じ画像を付ける
- **エラー**：失敗した手順だけ。`failed_lines` の `message` をそのまま（改行は `\n`）。同じ番号が何度も出るときは、最後の回に付ける

## 言い換えの表（ログ → 文言）
ログの行 `[番号] コマンド(引数1, 引数2, {…})` を、次の文言にする。`{0}` `{1}` は引数の順番（0から）。引数の `[ ]` は外す。`{…}`（オプション）の引数は数えない。

| コマンド | 日本語 | 英語 |
|---|---|---|
| openBrowser(app_reinstall) | ブラウザを開く(プロセス再起動) | Open browser by process restart |
| openBrowser(without_clearing_app_info) | ブラウザを開く(初回のみプロセス再起動) | Open browser by first-time-only process restart |
| navigateToUrl | {0} に遷移 | Navigate to URL {0} |
| click | {0} をクリック | Click {0} |
| assertVisible | UI要素 {0} が表示されているか確認 | Assert UI element {0} is visible |
| input | {0} に {1} とテキスト入力 | Input {1} to {0} |
| storeValueToVariable | 変数 {1} に {0} の値を保存 | Store value of {0} in variable {1} |
| assertEqualsValue | UI要素 {0} の値が {1} と一致するか確認 | Assert value of UI element {0} equals {1} |
| selectNewWindow | 新しいタブ・ウィンドウを選択 | Select new tab/window |
| webApi | Web APIコール {method（大文字）} {url} | Web API call {method} {url} |
| ifExists | UI要素 {0} が存在する場合 | If UI element {0} exists |
| ifContainsVariable | 変数 {0} の値が {1} を含む場合 | If value of variable {0} contains {1} |
| assertWithAi | AIで確認：{0} | Assert with AI : {0} |
| sharedStep: 名前 | 共有ステップ\n{名前}（印 `s`） | Shared step\n{名前}（印 `s`） |
| comment | // {0}（印 `c`） | // {0}（印 `c`） |
| blankLine | （文言は空。印 `b`） | （同じ） |
| storeFixedValueToVariable | 変数 {0} に {1} という固定値を保存 | Store fixed value {1} in variable {0} |
| repeatUntilEqualsVariable | 変数 {0} の値が {1} と一致するまで繰り返す | Repeat until value of variable {0} equals {1} |
| arithmeticOperation | 四則演算: 変数 {0} に {2} {演算} {3} の計算結果を保存 | Arithmetic operation: Store {2} {演算} {3} to variable {0} |
| outputToLog | {0} をログに出力 | Output {0} to log |
| assertEqualsVariable | 変数 {0} の値が {1} と一致するか確認 | Assert value of variable {0} equals {1} |
| assertContainsValue | UI要素 {0} の値が {1} を含むか確認 | Assert value of UI element {0} contains {1} |
| takeScreenshot | {0} という名前で画面キャプチャを取得 | Take screenshot with name {0} |
| storeCurrentSecondBasedUniqueValueToVariable | 変数 {0} に現在時刻を元に生成したユニークな値を保存 | Store a unique value generated based on the current time in variable {0} |
| ifVisible | UI要素 {0} が表示されている場合 | If UI element {0} is visible |
| ifEqualsVariable | 変数 {0} の値が {1} と一致する場合 | If value of variable {0} equals {1} |
| assertUrl | URLが {0} と一致するか確認 | Assert URL equals {0} |
| clickAndDownload | {0} をクリックしてファイルダウンロード | Click and download {0} |
| assertFileDownloaded | ファイル {0} がダウンロードされたことを確認 | Assert file {0} download is completed |
| uploadFile（`{source: asset, file_name: [名前]}` のとき） | {0} をクリックしてアップロード: アセットファイル: {名前} | Click {0} and upload asset file: {名前} |
| inputKeyBrowser（2つ目のキーが空のとき） | {キー} をキーボードキー入力 | Input keyboard key for {キー} |
| dateCalculation | 日時計算: 変数 {変数} に {いつ} の {何} を保存 | Date calculation: {何} {いつ} to variable {変数} |
| assertExists | UI要素 {0} が存在するか確認 | Assert UI element {0} exists |
| check | {0} にチェックを入れる | Check {0} |
| otherwise （後ろに if…） | または、 {後ろの if… の文言}（条件分岐の印は付けない） | Otherwise, {後ろの if… の文言} |

- 四則演算の {演算}：ログの `plus` は `+`。ほかの演算はログのまま残す
- **日本語の空白**（公式 PDF の文字に合わせる）：表の `{0}` `{1}` の前の空白は消す。後ろの空白は、入れた引数が英数字・記号（半角）で終わるときだけ残し、日本語・全角で終わるときは消す（例 `変数Today の値が${Last day} と一致する場合`、`次へをクリック`、`「Email」入力エリアにclark@example.com とテキスト入力`）。四則演算・日時計算・キーボードキー入力・アップロード・Web APIコール・「または、 」の後ろは表のまま。英語は表のまま
- **引数のある共有ステップ**（steps の `shared_step` の行に `params.args` があるとき）：公式 PDF と同じく引数名を出す
  - 共有ステップの行：名前の下に、`args` の順に `\n<引数名>: <値>` を1行ずつ足す（例 `共有ステップ\nホームのURLを確認する\nClickTarget: Home\nURL: https://…`）。値が文字ならそのまま、UI 要素（`{uiId, uiElementId}`）なら、中の手順で同じ引数名の `params` の `uiElementName`。値が分からない引数が1つでもあれば、その行には引数を足さない
  - 中の手順：steps の `step_param_names`（例 `{"target": "ClickTarget"}`）があれば、`params` のその値（UI 要素は `uiElementName`）と同じ引数を `<引数名>: <値>` にしてから表に当てはめる（例 `ClickTarget: Home をクリック`、`Click ClickTarget: Home`）
- 値を渡す UI 要素：引数が `[名前,値]` の形なら `名前(値)` と書く（例 `[Date,${Day}]` → `Date(${Day})`）
- inputKeyBrowser の {キー}：`first_modifiers` と `first_key` を ` + ` でつなぐ。`use_command_key: true` なら `Control` を `ControlまたはCommand`（英語 `Control or Command`）にする（例 `ControlまたはCommand + -`）。`second_key`・`second_modifiers` があるときは表にないコマンドとして扱う
- dateCalculation：`{variable: …, date_type: …, date_format: …, duration_array: […]}` から次のとおり。表にない組み合わせは、表にないコマンドとして扱う
  - {何}：`MPD-DATE-FNS-FORMAT` と `LL` → 月（Month）／`MPD-DATE-FNS-FORMAT` と `dd` → 日（Day of month）／`MPD-LAST-DAY-OF-MONTH` と `dd` → 月末日（Last day of month）
  - {いつ}：`[0,0,0,0,0,0,0]` → 現在（now）／`[0,0,1,0,0,0,0]` → 1週間後（in 1 week）
- **条件分岐**（if で始まるコマンド）：文言の前に `条件分岐\n`（英語 `Conditional branch\n`）を付ける。条件の結果の行（条件が満たされました等）は出さない
- **繰り返し**：ログで `[26] (2) repeatUntil…` のように回数が付いた行は、文言の前に `繰り返し 2\n`（英語 `Repeat 2\n`）を付ける
- **終わりの行**（ログに出ない行）：手順2 の steps にある `statement_end`・`else` を、次の決まりで step の行として足す。印・エラーは空、画像は `-`
  - `statement_end`：対応する開始の行（同じ階層をさかのぼって、間の終わりの行と対にならない最初の `if…`／`repeat…`）がログにあれば、`条件分岐終わり`（英語 `End branch`）か `繰り返し終わり`（英語 `End loop`）を出す
  - `else`：対応する `if…` がログにあり、かつ `else` から次の `else`／`statement_end` までの間の手順がログに1つでもあれば、`その他の場合`（英語 `Otherwise`）を出す（実行しなかった側は出さない）
  - 対応する開始の行を探すとき、`just_under_else_parts` が付いた `if…`（「または、〜の場合」の行）は開始の行として数えない
  - 置く場所：その番号より小さい手順の、最後の行のあと（繰り返しなら最後の回のあと）。`disabled` の手順は無視する
  - 例：steps が 1 if_exists・2 click・3 statement_end・4 click、ログが [1]・[4] なら、1（条件分岐）→ 3（条件分岐終わり）→ 4 の順に書く
- **表に無いコマンド**：ヘルプセンターの「コマンド一覧」（https://support.magic-pod.com/hc/ja/articles/4409927190425 。MagicPod MCP サーバーの `find_help_center_article`（article_id は文字列の "4409927190425"、locale は "ja"）で読める）の名前に当てはめる。見つからなければ、Python 版と同じ読める形（日本語 `コマンド <コマンド名>：<引数>`、英語はコマンド名を小文字の語に分けて `<words>: <引数>`。例 `fooBar([A], B, {…})` → `コマンド fooBar：A, B`／`foo bar: A, B`。引数は `{…}` を除く）で書き、ユーザーに伝える（推測で訳さない）
- よく出てくる新しいコマンドは、この表と Python 版（scripts/from_mcp.py の `WORDS`）の両方に足す（2つの版で文言をそろえる）

## 例
テストケース 10 のテスト実行 55（キーは `10-55`）の場合。
```
meta	lang	ja
meta	org	MyOrg
meta	project	MyProject
meta	batch	123
meta	created	2026-01-15 09:30
case	1	10	1_お問い合わせページを開く	お問い合わせページを開く	failed	2026年01月15日 09:00:05	2026年01月15日 09:01:40	00:01:35	https://app.magicpod.com/MyOrg/MyProject/batch-run/123/1/
step	0	o	-	ブラウザを開く(プロセス再起動)	
step	1		img/10-55_1.jpg	https://example.com/ に遷移	
step	2		img/10-55_2.jpg	条件分岐\nUI要素 お知らせを閉じる が存在する場合	
step	4		-	条件分岐終わり	
step	5	c	-	// お問い合わせページへ進む	
step	6	f	img/10-55_6.png	お問い合わせ をクリック	UI要素「お問い合わせ」が見つかりません
```

## 使用量の目安
- AI が書く report.tsv は、1手順あたり約50文字（4件・54手順で約5,000文字・5千〜7千トークン）
- 画面キャプチャは URL で取るため、会話を通る画像は失敗した手順の画像だけ（URL で取れず1枚ずつ受け取るときは、手順50個で約13万トークン）
