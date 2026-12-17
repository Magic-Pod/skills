# モバイルWeb → モバイルアプリのプロジェクト（B）

スマホの端末で Chrome（Android）または Safari（iOS）を起動して、サイトを操作する。以降の表と手順は Android の Chrome がベース。iOS の Safari は「iOS の Safari」のセクションも参照すること。

判定の意味は command-mapping.md の「判定」と同じ。**この表は目安で、`start_session` の応答のコマンド一覧を正とする。**

## テスト設定（手順1）

- テスト実行設定のテスト対象アプリは何でもよい
- テスト実行設定の詳細設定「Chromeの初回起動画面」はユーザーに「スキップ」に設定してもらう（一覧では確認不可、MCPから変更不可）。実機では「スキップ」が効かないので、`if_exists` で閉じる
  https://support.magic-pod.com/hc/ja/articles/64455170462617

## テストケースの最初の2ステップ

| 順 | コマンド | 指定 | 役割 |
|---|---|---|---|
| 1 | `launch_other_android_app` | `app_type`=`app_package`、`value`=`com.android.chrome`、`app_launch_mode`=`restart_process_and_clear_app_data` | 前のテストのログイン・カートなどを消して起動する |
| 2 | `open_deep_link_android` | `app_type`=`chrome`、`uri`=開始のURL | サイトを開く |

- fixture の Cookie・localStorage の消去は、1 で代える。`restart_process`（消さない指定）では状態が残る
- 開始方法（テスト対象アプリの起動）は変えなくてよい
- この2ステップは共有ステップの候補。最初の取り込みは、2 まで実行してから行う
- **2 が成功しても、サイトが開いていないことがある**。最初の取り込みの前に、`capture_ui` の画像などでサイトが表示されていることを確かめ、違えば 2 をもう一度実行する
- 一括実行でも起こりうるので、開いた後に「最初の画面の要素がなければ（`if_not_exists`）もう一度開く → `statement_end`」を足す案を `確認する` として示してよい
- この起動のしかたでは、新しいタブのページとサイトの2つのタブになる。戻る操作の結果が想定と違うときは、これも疑う

## 取り込みとロケーター

- ページの中身は `capture_ui` の `enable_hybrid_app_scan: true` で取り込む。HTMLの id・CSS がそのまま使え、要素は `is_webview: true`
- ロケーターを付けるとき（`add_locator`）も `is_webview: true` を指定する
- Chrome の部品のロケーターが `id=${APP_PACKAGE}:id/url_bar` の形で取り込まれた場合、`id=com.android.chrome:id/url_bar` のようにパッケージ名を直接書く
- 画面の外のボタンは基本的に `tap` で押せるが、押せない場合は `swipe_to` を使う（iOS は下の節を読む）

## 操作と確認

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| タップ / `send_keys` | `変換する` | `tap` / `input` | |
| セレクトボックス | `変換する` | `select_webview` | 表示される文字で選ぶ（取り込み結果の `options` で確かめる） |
| テストの途中の `driver.get(url)` | `確認する` | `open_deep_link_android` | 新しいタブで開くことがあり、戻る操作の結果が変わりうる。実行して確かめる |
| `back()` | `変換する` | `tap_system_button`（`back`） | |
| `forward()` | `変換する` | Chrome のメニューボタンを `tap` → 「進む」を `tap` | Chrome のバージョンにより壊れる可能性がある |
| `refresh()` | `確認する` | Chrome のメニューの再読み込みボタン | Chrome のバージョンにより壊れる可能性がある |
| 文字・表示・存在の確認 | `変換する` | `assert_equals_value` / `assert_contains_value` / `assert_visible` / `assert_not_exists` など（iOS は `assert_visible` を使わない） | command-mapping.md の「確認が正しく働くかを確かめる」を行う |
| URL の確認 | `確認する` | アドレスバー（`url_bar`）に `assert_equals_value` / `assert_contains_value` | `https://www.`、末尾の `/` は表示されないので、確かめられない（例：`example.com`）。Androidのみ、パスとクエリは確かめられる |
| 新しいタブに移る（`switch_to.window`） | `変換する` | ステップは不要 | リンクを押すと新しいタブが前面になる |
| iframe への切り替え（`switch_to.frame` など）と、元に戻す操作 | `変換する` | ステップは不要 | `enable_hybrid_app_scan` の取り込みに iframe の中の要素も入り、そのまま操作・確認できる（Android の Chrome で確認。iOS の Safari は未確認） |
| タブを閉じて元に戻る | `変換する` | `tap_system_button`（`back`） | |
| タブの数の確認 | `確認する` | 省く | 失われること：タブがちょうど何個か |
| タイトルの確認 | `確認する` | ページ内の見出しなどの確認に代える | 失われること：`<title>` が正しいこと |
| Cookie・localStorage の読み書きや確認 | `変換しない` | — | 対応するコマンドがない。画面の表示で代えられる場合は `確認する` として提案する |
| JavaScript の `scrollIntoView` | `確認する` | `swipe_to` | WebView の要素でも動く。スクロールしたかはスクリーンショットで確かめる |
| そのほかの JavaScript | `変換しない` | — | ページのJavaScriptを実行するコマンドはない |
| JavaScript のアラート | `確認する` | 表示されたダイアログを取り込んで操作する | 未確認 |

## iOS の Safari

以下の表にない操作は Android の表に従う。

### 最初の2ステップ

| 順 | コマンド | 指定 | 役割 |
|---|---|---|---|
| 1 | `launch_other_ios_app` | `app_file`=`{}`、`app_type`=`bundle_id`、`value`=`com.apple.mobilesafari`、`app_launch_mode`=`restart_process_and_clear_app_data`（実機では `restart_process`） | ログインやカートの状態を消して起動する（実機では消えない） |
| 2 | `open_deep_link_ios` | `app_type`=`safari`、`uri`=開始のURL | サイトを開く |

- 実機では、`bundle_id` で指定したアプリのデータを消せず、`restart_process_and_clear_app_data` はエラーになる。`restart_process` で起動すると前のテストの状態が残るので、ログアウトやカートを空にする操作を最初に足す案を `確認する` で示す
- シミュレーターでも、データを消せないことがある。前のテストの状態が残っていないことを確かめる
- 新しいタブのページのままになる現象は起きない

### Android と違う点

| 項目 | iOS の Safari |
|---|---|
| ページの要素のタップ | 本物のタッチとして扱われないことがある。**戻る・進む、新しいタブを確かめる画面遷移では、ネイティブの要素（Safari の画面上の表示）をタップする**。ページの要素（CSS ロケーター）でリンクをタップすると、戻るボタンで1つ前の画面を飛ばしたり、`target="_blank"` のリンクで新しいタブが開かなかったりした。ネイティブの要素の例：`xpath=(//XCUIElementTypeButton[@name='View details for …'])[2]`、`-ios class chain=**/XCUIElementTypeLink[`name == "LinkedIn"`]` |
| `swipe_to` の目印 | ページの要素を目印にすると、画面に出る前に止まった。ネイティブの要素（例：`xpath=//*[contains(@name,'All Rights Reserved')]`）を目印にする |
| `assert_visible` | `assert_exists` / `assert_not_exists` を使う |
| 戻る | `tap_system_button`（back）はない。戻るボタン（`accessibility id=BackButton`）を `tap` |
| 進む | 進むボタン（`accessibility id=ForwardButton`）を `tap`。戻った後にだけツールバーに表示される |
| タブを閉じて元に戻る | 戻るボタン。リンクから開いたタブでは、タブが閉じて元のタブに戻る |

## 変換計画（手順4）

前提の表は次のように書く。

| 項目 | 内容 |
|---|---|
| テストの種類 | モバイルWeb。根拠：`browserName` の行 |
| 変換先 | モバイルアプリのプロジェクト（端末の Chrome）。ヘルプ：https://support.magic-pod.com/hc/ja/articles/6468506561561 |
| OS | Android / iOS |
| テスト設定 | 名前（番号）。端末・OSバージョン |
| 初期化 | テストの最初に Chrome のデータを消して起動 |

- 「確認したいこと」に、確かめられなくなること（URLの `https://`、タイトル、Cookie など）を入れる
- 同じ端末の Chrome のデータが消えることを「こう進めるもの」に書く

## 手順5・6

アプリの手順（端末の起動、取り込み、実行、終了）をそのまま使う。報告書には、どの端末の Chrome / Safari で確かめたかを書く。
