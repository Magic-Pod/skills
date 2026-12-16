# MagicPod MCP の動きと対処

## テスト設定とアプリ

- `list_test_settings` の `os`・`version`・`model`・`app_type`・`bundle_id` で、変換元の capabilities と合うかを確かめる
- アプリのアップロードとテスト設定の作成は、ユーザーに画面で行ってもらう
- 最初のテストケースで起動して、テスト対象アプリの最初の画面が出ることを確かめる
- 端末の言語で文言が変わる。元のテストの前提と違えば伝える

## こうなったら、こうする

多くはブラウザのプロジェクトで確かめられた動き。モバイルで当てはまらなければ、事実を伝える。

| 起きること | 対処 |
|---|---|
| `manage_device`（start）が端末の使用中・終了処理中で失敗 | 90秒以上待つ。90秒おきに5回まで（「3回で報告」に数えない） |
| `manage_device`（start）が `Failed to allocate cloud device` | すぐに1回やり直す。また失敗したら、90秒おきに5回まで |
| `manage_device`（start）が長くかかり、バックグラウンドの処理になる | 完了の通知を待ってから次の操作をする。完了前の `execute_partial_steps` は「Cloud Device is not ready」で失敗する（「3回で報告」に数えない） |
| `execute_partial_steps` が「Device not started」 | start し直して最初から実行する |
| 共有ステップが「is not registered in this project」 | `search_shared_steps` で名前を検索してから `edit_steps` |
| 保存が「modified by another user」 | `force_refresh=True` で読み直してから編集 |
| 「Step with ref … not found」 | `read_test_case` で `ref` を取り直す |
| 401（`Token is expired`） | `start_session` を呼び直す |
| 「This UI has already been edited」 | 直前の編集の `new_ui_id` を使う |
| `edit_ui_elements` の `delete_locator` が「No deletable locator found」 | `add_locator` だけでよい（置き換えになる） |
| 失敗時の画面が、テストと関係ない端末のシステムダイアログ（例：「Bluetooth keeps stopping」） | 1回やり直し、報告書の「端末で確かめたこと」に書く。直後の実行で画面にある要素が見つからない場合も、画面を確かめてもう1回だけやり直す |

- 前面で `sleep` できない環境では、待つコマンドをバックグラウンドで実行し、終わってからやり直す
- `execute_partial_steps` が失敗しても `error_message` と `details` が空のことがある。原因は `get_test_run`（kind=`result`）で見る
- 成否は `list_test_runs` の `status` ではなく `get_test_run`（kind=`result`）で確かめる
- `ai_generated_summary` は判断の根拠にしない
- MCPからテストケースは削除できない

## 端末の状態が残る

- 部分実行で変えた端末の設定（機内モード、開いた通知パネルなど）は、同じ端末で最初から実行しても残る。開始方法でデータを消して戻るのはアプリだけ。端末の設定や OS の画面を操作するテストでは、最初から実行する前に状態を戻す
- 画面が消えている間（ロック中）は、`capture_ui` が `Failed to capture UI` になる。ロックが効いている手がかりになる

## 失敗の理由を調べる

| 実行 | `get_test_run` の指定 |
|---|---|
| データパターンなし | `data_pattern_number` を付けない（付けると404になることがある） |
| データパターンあり | **実行した行の番号**（表の上から1始まり）を `data_pattern_number` に付ける。4行目だけを実行したなら `4`。付けないと `failed_lines` が空になり、実行していない行の番号は404になる |

- `result` と `log_search` の両方に同じ指定をする
- 失敗した `step_number` や、スクリーンショットを取る `step_number` がどのステップかは `kind=steps` で確かめる（コメントも番号に数える。途中までの実行では、テストケースの上から数えた番号と一致しないことがある。1ステップだけの実行で `step_numbers: ["1"]` が「does not exist」になることもある。その場合は `log_search`（`test_run_log`）で失敗の理由を読む）
- 番号の数え方が違う：`execute_partial_steps` の `data_indexes` は0始まり、`get_test_run` の `data_pattern_number` は1始まり
- `failure_analysis` は空のことが多いので、当てにしない
- `log_search` の正規表現で `(?i)` を使うときは、先頭に置く
