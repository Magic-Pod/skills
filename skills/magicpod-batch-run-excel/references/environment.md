# 動く環境の詳細

SKILL.md の「対応環境」の補足。AI ツールの違いや Windows の懸念で迷ったときに読む。

## AI ツールごとの違い
| 項目 | Claude Code | ChatGPT（Codex） | Antigravity |
|---|---|---|---|
| Mac で試した結果 | ○（このスキルを作った環境） | △（ChatGPT デスクトップの一部で `get_test_run` の項目が断られることがある。下の「道具が断られる」で直る見込み） | ○ |
| MagicPod MCP サーバーの追加 | `claude mcp add --transport http magicpod https://app.magicpod.com/mcp` のあと `claude mcp login magicpod`（Claude デスクトップアプリはコネクタから） | `codex mcp add magicpod --url https://app.magicpod.com/mcp`。ChatGPT のチャット（プラグイン）で使えるのは Business・Enterprise・Edu・Pro プランだけ | 設定ファイル `mcp_config.json` に `"serverUrl": "https://app.magicpod.com/mcp"` を足して Authenticate |
| 失敗した画面の画像（SKILL.md の手順3） | ファイルとして受け取れる | ファイルで渡されないときは、手順4の URL での取得で取る | 同じ |
| サブエージェント（キャプチャを1枚ずつ取るとき） | 使える | なければ自分で順に行う（時間と使用量が増えるので先に伝える） | 同じ |
| PDF にするとき | 権限の設定による（確認が出たら許可する） | サンドボックスの中ではブラウザが落ちることがある → HTML が残るので、追加の権限で実行し直す | 同じ |
| 自動モード（毎日1回） | 定期タスクで動かせる | AI ツールの定期実行の機能があれば使う。なければ毎日呼び出す | 同じ |
| 道具が断られる・見つからないとき | ― | ChatGPT は新しい道具を自動では取り込まない。ワークスペースの Admin・Owner に MagicPod のツール一覧を更新してもらう | ― |
- ここに書いたことは、2026-11-26 時点の各 AI ツールの公式資料と、試した結果をもとにしている。AI ツールの更新で変わることがある

## テストレポートの PDF から作るとき（`references/from-pdf.md`）
| 項目 | Claude Code | ChatGPT（Codex） | Antigravity |
|---|---|---|---|
| Mac で試した結果 | ○ | ○ | ○ |
| MagicPod MCP サーバー | 要らない | 要らない | 要らない |
| 部品のインストール（準備） | 確認が出たら許可する | サンドボックスの中では止まることがある → 追加の権限で実行する。`AssertionError` が出たら `--no-compile` | サンドボックスの中はネットワークが使えないことがある → 追加の権限で実行する |
| PDF にするとき | 権限の設定による（確認が出たら許可する） | サンドボックスの中ではブラウザが落ちることがある → HTML が残るので、追加の権限で実行し直す | 同じ |

## Excel の組み立ての版ごとの違い
| | Python なし版（`scripts/no-python/`。Mac の基本） | Python 版 |
|---|---|---|
| 必要なもの | bash・awk・zip（無ければ tar）・curl。いずれも OS に最初から入っている（インストール不要） | Python 3 と openpyxl・Pillow（下の「準備」で1回だけ入れる）、curl |
| PDF | Chrome か Edge（Mac・Windows・Linux の標準の場所と PATH から探す） | Chrome か Edge（Mac・Windows・Linux の標準の場所と PATH から探す。環境変数 `CHROME` で場所を指定することもできる） |
| ブラウザが無いとき | PDF の代わりに HTML を残す（ブラウザで開いて印刷すれば PDF になる） | 同じ |
| 画像の軽量化 | Mac のみ（`sips`）。ほかの OS では元の画像のまま入る（見た目は同じ。ファイルが重くなる） | どの OS でも行う（Pillow） |
| 手順の言い換え | すべて AI が行う（`references/no-python.md` の表） | スクリプトの表（`WORDS`）で行う。表に無いものだけ AI が行う |
| 使用量 | 一括実行が大きいと、手順の言い換えを AI が行うぶん多くなる | 一括実行が大きいとき（手順が多いとき）は少ない |
| 動作を確認した環境 | Mac | Mac |
| 使うとき | Mac の基本 | ユーザーが指定したとき |

## Windows を対象外にしている理由（分かっている懸念）
Windows では検証が終わっていない。Windows で使うと、次のことが起きる心配がある
- Windows で試したとき、スキルがプロジェクトの選択から始まらなかった（このスキルでは、MagicPod MCP サーバーの接続の確認とプロジェクトの選択を先頭に置いている）
- Windows の PowerShell で作業ファイルを書くと UTF-16 や Shift_JIS になり、文字化けや読み取りの失敗が起きることがある（止まる確かめは入れたが、Windows では確かめていない）
- 会社の設定で、PowerShell のスクリプトの実行が禁止されていることがある
- AI ツール（ChatGPT の Codex・Antigravity）は、Windows ではコマンドを PowerShell で動かす。サンドボックスの中では、ネットワークや画面なしのブラウザが止まることがある
- Windows 用の手順（Python 版の準備・PowerShell での作業ファイルの書き方）は、Windows で動かしていない
