---
name: magicpod-pdf-to-excel
description: Combines the test report PDFs of a MagicPod batch run (the zip or folder exported from the batch run screen, with one PDF per test case) into one Excel file and one PDF with a summary page. It keeps each test case's result, run time, AI summary, screenshots, and failures, and adds a list of all test cases. Mac only, and needs Python 3. Exporting test reports is an Enterprise plan feature. No MagicPod MCP Server connection is needed. Use when asked, for example, "turn these test report PDFs into Excel" or "combine the test reports into one PDF". To build the report from the MagicPod MCP Server instead, use magicpod-batch-run-excel. / MagicPod の一括実行の「テストレポート（PDF）」の zip（またはフォルダ）を、1つの Excel と、一覧ページ付きの1つの PDF にまとめる。テストケースごとに分かれた PDF の内容（結果・実行時間・AI による要約・手順ごとの画面キャプチャ・失敗の内容）に、全テストケースの一覧を足す。Mac 専用で、Python 3 が必要。テストレポートの出力はエンタープライズプランの機能。MagicPod MCP サーバーへの接続は不要。「テストレポートの PDF を Excel にして」「report_〇〇_batch_run_〇〇 をエクセルに」「テストレポートを1つの PDF にまとめて」などで使う。MagicPod MCP サーバーから作るときは magicpod-batch-run-excel を使う。
license: MIT
---

# テストレポート（PDF）を Excel・PDF にまとめる

## 対応環境（使う前に確かめる）
| 項目 | Mac |
|---|---|
| 対応 | ○（動作を確認済み） |
| 最初から入っているもの（インストール不要） | なし（Python は自分で入れる） |
| **インストールが必要なもの** | **Python 3**（python.org から。または Homebrew）と、部品の **PyMuPDF・openpyxl・Pillow**（下の「準備」で1回だけ入れる）。PDF の文字と画像を読むのに PyMuPDF が要るため、Python なしでは使えない |
| PDF にするとき | Google Chrome か Microsoft Edge（見つからないときは、PDF の代わりに HTML を残す。ブラウザで開いて印刷すれば PDF になる） |
| AI ツール | パソコンでコマンドを実行でき、スキルを使えるもの（Claude Code・ChatGPT の Codex・Antigravity。違いは下の「AI ツールごとの違い」） |
| MagicPod | MCP サーバーへの接続は要らない（テストレポートの PDF だけで作る）。テストレポートの出力は、エンタープライズプランの機能 |
| 対応するテストレポート | 日本語・英語で出力したテストレポート（言語は PDF から自動で判定し、Excel の見出しも同じ言語にする。1つの zip に日本語と英語が混ざっているときは止まる） |
- Linux は試していない（対象外）

### AI ツールごとの違い
| 項目 | Claude Code | ChatGPT（Codex） | Antigravity |
|---|---|---|---|
| Mac で試した結果 | ○（このスキルを作った環境） | ○ | 同じ |
| MagicPod MCP サーバー | 要らない | 要らない | 要らない |
| 部品のインストール（準備） | 確認が出たら許可する | サンドボックスの中では止まることがある → 追加の権限で実行する。`AssertionError` が出たら `--no-compile` | サンドボックスの中はネットワークが使えないことがある → 追加の権限で実行する |
| PDF にするとき | 権限の設定による（確認が出たら許可する） | サンドボックスの中ではブラウザが落ちることがある → HTML が残るので、追加の権限で実行し直す | 同じ |
- ここに書いたことは、2026-11-26 時点の各 AI ツールの公式資料と、試した結果をもとにしている。AI ツールの更新で変わることがある

### 間違った結果を出さないために（必ず守る）
- **Windows のパソコンで使うときは、作業の最初に必ず伝える**：「このスキルは Mac 向けです。Windows では検証が終わっていないため、一部正しく動かない可能性があります。結果は MagicPod の画面と見比べてから使ってください」。伝えたうえで進めてよい。途中で動かないところがあれば、どの手順で何が起きたか（エラーの文をそのまま）を伝えて止まる（代わりのやり方を自分で作らない）
- コマンドが「文字コードが UTF-8 ではない」「文字化けがあります」「JSON として読めない」で止まったら、その結果は使わない。作業ファイルを UTF-8 で書き直して実行し直す。結果の数字や画像を自分で作って代わりにしない
- 渡す前に、出力のテストケースの数・手順の数が、受け取ったテストレポートの PDF の数と合うか確かめる（`<n> test cases, <m> steps` の表示）。合わないときは渡さずに止まり、違いを伝える

### 分かっている制限
- Windows は対象外（検証が終わっていない。下の「Windows を対象外にしている理由」）。Linux は試していない（対象外）
- Mac でも Python 3 と部品（PyMuPDF・openpyxl・Pillow）が要る
- 読めるのは日本語・英語のテストレポートだけ。1つの zip に両方が混ざっていると止まる
- テストレポートの見た目が変わると読めないことがある（そのときは、どの PDF かを出して止まる）

MagicPod の一括実行画面の「︙」→「テストレポートを出力」でダウンロードした zip（テストケースごとに PDF が1つずつ入っている）を、1つの Excel（と、それを変換した1つの PDF）にする。
- 「一覧」シート：全テストケースの結果・時間・各シートへのリンク
- テストケースごとのシート：テストレポートと同じ見出し（実行時間・URL・AI による要約）と「番号｜画面キャプチャ｜手順｜エラー」の表。失敗した手順の行は赤
- PDF にすると、1ページ目が一覧、2ページ目からがテストケースごとのページになる（一覧のリンクから各ページへ移れる）


### Windows を対象外にしている理由（分かっている懸念）
検証が間に合っていないため、今回は Mac だけで出す。Windows で使うと次のことが起きる心配があり、直して確かめてから対象にする
- Windows で試したとき、スキルがプロジェクトの選択から始まらなかった（原因はまだ調べていない。MagicPod MCP サーバーの接続の確認とプロジェクトの選択を先頭に置いたが、Windows では確かめていない）
- Windows の PowerShell で作業ファイルを書くと UTF-16 や Shift_JIS になり、文字化けや読み取りの失敗が起きることがある（止まる確かめは入れたが、Windows では確かめていない）
- 会社の設定で、PowerShell のスクリプトの実行が禁止されていることがある
- AI ツール（ChatGPT の Codex・Antigravity）は、Windows ではコマンドを PowerShell で動かす。サンドボックスの中では、ネットワークや画面なしのブラウザが止まることがある
- Windows 用の手順（Python 版の準備・PowerShell での作業ファイルの書き方）は、Windows で動かしていない

## 前提
- MagicPod への接続は不要（テストレポートの PDF だけで作る）
- **Excel・PDF は、今回受け取ったテストレポートの PDF だけで作る**。読めなかった PDF や欠けた手順を、ほかのフォルダのファイル・前の出力・推測で埋めない。読めなかったときは、どの PDF で何が起きたかを伝えて止まる
- テストレポートの出力は、エンタープライズプランの機能

## 準備（初回だけ）
`python3 --version` で Python 3 が入っているかを確かめる。入っていなければ、python.org から入れてもらう（Mac で `python3` を打つと「コマンドライン・デベロッパツールを入れますか」と出ることがある。入れれば Python 3 も使える）。インストールはユーザーに確かめてから行う。

部品の版は、動作を確かめた版に固定する（Python 3.13・PyMuPDF 2.1・openpyxl 3.1.5・Pillow 13.0.0）。

Mac：
```bash
python3 -m venv ~/.magicpod-excel && ~/.magicpod-excel/bin/pip install -q "pymupdf==2.1" "openpyxl==3.1.5" "pillow==13.0.0"
```
以後、スクリプトは `~/.magicpod-excel/bin/python -I <このフォルダ>/<スクリプト>` で動かす。

- インストールで `AssertionError` などが出て止まるとき（サンドボックスの中や、新しい Python で起きることがある）は、`pip install` に `--no-compile` を付けて入れ直す
- `magicpod-batch-run-excel` の Python 版と同じ場所（`~/.magicpod-excel`）を使う。両方使うときは、部品を全部入れておけばよい

## 最初に聞くこと
1. **テストレポートの場所**：ダウンロードした zip（`report_<プロジェクト>_batch_run_<番号>.zip`）か、展開したフォルダ（中のフォルダも探す。読むのは `001_….pdf`・`002_001_….pdf` の形の名前の PDF だけで、このスキルが作った PDF などは読まない）。「ダウンロードの中の一番新しいもの」と言われたら、ダウンロードフォルダの `report_*` を新しい順に見せて確かめる
   - Mac でダウンロードフォルダが読めない（Operation not permitted）ときは、作業できるフォルダにコピーしてもらう
2. **形式**：Excel と PDF の両方 / Excel だけ / PDF だけ
3. **保存先**：保存するフォルダとファイル名（候補として「zip と同じフォルダに同じ名前（`.xlsx`・`.pdf`）」を出してよいが、ユーザーが選ぶ）

形式と保存先は、初めて使うときに必ずユーザーに聞く。AI が決めない。

## 手順
1. **Excel を作る**：
   `~/.magicpod-excel/bin/python -I <このフォルダ>/from_pdf.py <zip かフォルダ> <保存先 .xlsx>`
2. **PDF にする**（PDF を選んだとき）：
   `~/.magicpod-excel/bin/python -I <このフォルダ>/xlsx_to_pdf.py <1 の .xlsx> <同じ名前の .pdf>`
   - A4 横。シートごとにページが分かれる。色・リンク・キャプチャもそのまま入る。PDF だけでよいときは、作ったあと Excel を消す
   - Chrome・Edge が見つからないと、PDF の代わりに `<同じ名前>.html` ができる（終了コード 2）。そのときは、HTML をブラウザで開いて印刷すれば PDF になるとユーザーに伝える
3. **確認**：出力の件数（テストケース数・手順数・PDF のページ数）を伝え、ファイルを開くか聞く。次のときは、そのまま伝える（テストレポートの見た目が変わった可能性がある）
   - エラーで止まった（読めない PDF の名前が出る。手順が1つも見つからない PDF があったときも止まる。そのときは Excel を作らないので、その PDF を外すか、正しいテストレポートに差し替えてもらう）
   - 手順数が0、またはテストケース数に比べて極端に少ない（1件あたり1〜2手順など）
   - PDF にしたとき、ページ数がテストケース数＋1（一覧）より少ない

## 見せ方
- 手順の文言・番号・AI による要約は、テストレポートに書かれているとおり（要約は実行したときのもの）
- **画像の大きさ**：横長（ブラウザ）は幅 360px。縦長（スマホの画面）は、Excel の行の高さの上限（409pt）に収まるよう、高さ 530px に合わせて縮める。画像はセルの上・左から 4px 内側に置き、罫線に重ねない（report_xlsx.py の `IMG_WIDTH_PX`・`IMG_MAX_HEIGHT_PX`・`IMG_PAD_PX`）
- ファイルの大きさの目安：キャプチャ1枚あたり約18KB。画像の解像度・画質は report_xlsx.py の `IMG_SCALE`・`IMG_QUALITY` で変えられる

## 気をつけること
- PDF にするとき、AI ツールのサンドボックスの中ではブラウザが途中で落ちることがある。そのときは `xlsx_to_pdf.py` が HTML を残して「追加の権限で実行し直す」と出すので、追加の権限で同じコマンドをもう一度実行する（権限の確認が出たらユーザーに許可をもらう）
- 一括実行の中に実行パターンが複数あると、テストレポートはパターンごとに出力される。パターンごとの zip を、それぞれ Excel・PDF にする
- データ駆動のテストケースは、データパターンごとに別のシートになる（一覧の No は「2-1」「2-2」、名前の後ろに「（データパターン 1）」）
- テストレポートは MagicPod の画面で作るもので、MCP や API では出力できない。テストレポートが無いときは、MagicPod MCP サーバーから作る `magicpod-batch-run-excel` を案内する
- Excel・PDF にはテストケース名・入力値・画面が入る。共有してよい相手かどうかは、利用者自身が判断する
