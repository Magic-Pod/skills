# モバイルWeb → ブラウザのプロジェクト（A）

判定（`変換する` / `確認する` / `変換しない`）の意味は command-mapping.md の「判定」と同じ。**この表は目安で、`start_session` の応答のコマンド一覧を正とする。**

## テスト設定（手順1）

- `list_test_settings` は `include_private: true` で呼ぶ。`device_type` がモバイルエミュレーションのものを使う
- 非公開の設定を使うときは、作った本人にしか見えないことを変換計画に書く
- なければ、ユーザーに以下を伝えて画面で作ってもらう：テスト実行設定の「端末の種類」で「モバイルエミュレーション(Chrome)」を選び、OS・機種・向きを指定する
- OS・機種・向きは `list_test_settings` の応答に含まれない。モバイルエミュレーションの設定を名前で示して選んでもらい、変換元の `platformName`・`deviceName` を添える
- 最初の取り込みで、画面がスマホ向けの幅の狭い表示になっていることをスクリーンショットで確かめる

## 変換計画（手順4）

前提の表は次のように書く。

| 項目 | 内容 |
|---|---|
| テストの種類 | モバイルWeb。根拠：`browserName` の行 |
| 変換先 | ブラウザのプロジェクト（モバイルエミュレーション）。ヘルプ：https://support.magic-pod.com/hc/ja/articles/6468506561561 |
| テスト設定 | 名前（番号）。モバイルエミュレーション（OS・機種は一覧で確認できないので、わかる範囲で） |
| 開始方法 | プロセス再起動 |

「確認したいこと」には、テストの種類に加えて、モバイルエミュレーションでは本物の端末やSafariの確認にならないことを必ず入れる。

## 手順5・6の読み替え

- アプリ用の command-mapping.md の対応表と locator-mapping.md は使わない
- このファイルの表にない操作（チェックボックス、ファイルのアップロード、マウスオーバー、ドラッグ＆ドロップなど）は、`start_session` の応答のコマンド一覧（Available commands）から探す
- iframe への切り替え（`switch_to.frame` / `switchTo().frame()` / `switchFrame()`）と、元に戻す操作（`switch_to.default_content()` など）はステップにしない。`capture_ui` で iframe の中の要素も取り込まれ、そのまま操作・確認できる
  - `<frameset>` で作られたページは取り込めない（`capture_ui` が「`<frameset/> tag is not supported`」になる）。その画面の操作は `変換しない` とし、ユーザーに伝える
- 前のテストの状態を消すステップは不要
- 開始方法は `test_start_mode` = `app_reinstall`（ブラウザの「プロセス再起動」）
- `manage_device` はブラウザの起動になる。`test_settings_number` にモバイルエミュレーションの設定を指定する
- `capture_ui` の画面外の要素は、`take_whole_page_capture` かスクロールで取り込む
- **各テストケースの最初のステップは `navigate_to_url`**（fixture などで開くURL）。ステップがないテストケースで画面を取り込むときも、`comment` ではなくこのステップを足して実行する
- ブラウザの起動はすぐ終わるので、計画に「端末の起動に数分かかる」とは書かない
- 「値が空なら入力しない」という分岐は、欄が最初から空であることを画面で確かめたうえで、空文字の `input` に置き換えてよい。この呼び出しはテストケースに直接書く
- 説明欄と報告書には、「モバイルエミュレーションで確かめた」と書く
- Aの実機はこの Skill では扱わない

## 画面の移動と操作

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| `driver.get(url)` / `browser.url(path)` | `変換する` | `navigate_to_url` | 相対パスは完全なURLにするか、テスト設定のベースURLがあれば `${BASE_URL}/…` |
| `back()` / `forward()` / `refresh()` | `変換する` | `back` / `forward` / `reload` | |
| `click()` / タップ | `変換する` | `click` | |
| `send_keys` / `setValue`（直前の `clear` を含む） | `変換する` | `input` | |
| Enterなどの特殊キー | `変換する` | `input_key_browser` | |
| セレクトボックス（表示文字で選ぶ） | `変換する` | `select` | |
| セレクトボックス（`value` で選ぶ） | `変換する` | `select` | 画面に表示される文字列に読み替える（`capture_ui` の結果の `options` で確かめる） |
| 要素までのスクロール（`scrollIntoView`、座標スワイプのループ） | `変換する` | `scroll_parent_target_to` | `direction`・`limit`・`parent_target` が必須（画面全体は `whole_screen`）。意図を `comment` に書き、スクロールしたかはスクリーンショットで確かめる |

## 確認

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| 文字の一致 / 部分一致 | `変換する` | `assert_equals_value` / `assert_contains_value` | |
| 表示されている（`is_displayed`、`toBeDisplayed`） | `変換する` | `assert_visible` | |
| 存在しない、件数が0（`not.toExist`、`len == 0`） | `変換する` | `assert_not_exists` | 作ったら一度失敗することを確かめる（command-mapping.md の「確認が正しく働くかを確かめる」） |
| 件数が n（`len == n`、`toBeElementsArrayOfSize(n)`） | `変換する` | n件目の `assert_exists` ＋ n+1件目の `assert_not_exists` | 位置を指定した XPath にする |
| URL の一致 / 部分一致 | `変換する` | `assert_url` / `assert_contains_url` | |
| タイトルの一致 / 部分一致 | `変換する` | `assert_title` / `assert_contains_title` | |
| 属性の確認 | `変換する` | `assert_attribute` | 入力欄の今の値は `assert_equals_value`（`value` 属性は読み込み時の値） |

## 待機

- 次の操作や確認の対象を待つだけの `WebDriverWait` / `waitFor…` はステップにしない（MagicPodは自動で待つ）
- URL の変化を待つ `wait.until(url_contains(...))` は、`assert_contains_url` にする。直後に要素の表示確認があれば、その後ろに置く（表示の確認は自動で待つため安定する）
- 要素が消えるのを待ってから次に進む処理は `wait_invisible` で残す。時間内に消えなければ失敗するので、確認の役目も残る

## Cookie・storage・JavaScript

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| Cookie の値を読んで確認（`get_cookie`、全件取得して名前で探す） | `変換する` | `store_cookie_value` → `assert_equals_variable` | 変数の値は実行ログ（`log_search` の `pattern` に `Variable:`）で確かめる。名前を指定して読めるので、全件取得して探す回避策は不要 |
| `delete_all_cookies` / `deleteCookies` | `変換する` | `clear_cookies` | 今開いているドメインの Cookie が対象 |
| Cookie の設定 | `変換する` | `set_cookie` | 名前と値だけを指定できる |
| JavaScript が `localStorage` を読むだけ | `変換する` | `store_local_storage_value` → `assert_equals_variable` | |
| JavaScript が storage を書く・消すだけ | `変換する` | `set_value_to_local_storage` / `clear_local_storage`（session も同様） | 前準備の消去は web-common.md の扱い |
| JavaScript の `scrollIntoView` | `変換する` | `scroll_parent_target_to` | |
| スクロール位置の確認（`window.scrollY` など） | `確認する` | 代わりのコマンドがない。省く案を示す | 失われること：実際にスクロールしたこと。後ろの `assert_visible` は画面の外でも成功しうるので、代わりにならない |
| 上記以外の JavaScript | `変換しない` | — | DOMを操作する JavaScript を実行するコマンドはない |

## タブ・ウィンドウ・アラート

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| 新しいタブに切り替える（`switch_to.window`） | `変換する` | `select_new_window` | |
| タブを閉じて元に戻る（`close` → 元に切り替え） | `変換する` | `close_window` → `select_previous_window` | 2つ続けて置く。`close_window` だけでは操作の対象が戻らない |
| タブの数の確認（`number_of_windows_to_be(2)`） | `確認する` | `select_new_window` が成功することで代える | 失われること：タブがちょうど2つであること |
| JavaScript のアラート | `変換する` | `assert_alert_message` / `close_alert` | |

## 変換できないもの

- 端末の機能（ホームボタン、バックグラウンド化、端末の回転、通知など）
- 通信の遮断やモック、コンソールの監視
- ネイティブの画面への切り替え（`NATIVE_APP`）。ブラウザのアドレスバーや権限ダイアログの操作を含む
