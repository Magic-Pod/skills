# Appium → MagicPod コマンド対応表

## 目次

判定 / 開始方法 / 画面の操作 / スワイプとスクロール / 要素の取得と確認 / 待機 / アプリと端末の制御 / アラートとダイアログ / WebView / テストの構造 / 変換できないもの / 確認が正しく働くかを確かめる

## 判定

| 判定 | 意味 | すること |
|---|---|---|
| `変換する` | 対応するコマンドがある | そのまま変換する |
| `確認する` | 置き換えはできるが意味が少し変わる、または人の作業が要る | **推測で変換しない。**置き換え案を示して承認を得る |
| `変換しない` | テストステップで表現できない | 変換せず、ファイル名・行番号・理由を報告する |

この表は目安。正式な一覧は `start_session` の応答の Available commands。パラメーターは `get_command_definition` で取得する（`shared_step` は取得できないので応答の書式を使う）。Appiumの列は主に Python だが、Java と WebdriverIO の同じ操作も同じ行で扱う。

## 言語ごとの呼び方

以降のセクションではPythonのコマンドをベースに記載しているため、Java / WebdriverIOの場合は以下の対応表を利用できる。

| Python | Java | WebdriverIO |
|---|---|---|
| `click()` | `click()` | `click()` |
| `clear()` → `send_keys()` | `clear()` → `sendKeys()` | `clearValue()` → `setValue()` |
| `driver.back()` | `driver.navigate().back()` | `driver.back()` |
| `hide_keyboard()` | `hideKeyboard()` | `driver.hideKeyboard()` |
| `background_app(n)` | `runAppInBackground(Duration)` | `driver.background(n)` |
| `switch_to.alert.accept()` | `switchTo().alert().accept()` | `driver.acceptAlert()` |
| `execute_script("mobile: …")` | `executeScript("mobile: …")` | `driver.execute('mobile: …')` |
| `switch_to.context()` | `context()` | `driver.switchContext()` |
| `driver.title` | `driver.getTitle()` | `toHaveTitle()` |
| `WebDriverWait(...).until(EC.…)` | `new WebDriverWait(...).until(ExpectedConditions.…)` | `waitForDisplayed()` / `waitUntil()` |

## 開始方法（capabilities）

先頭の起動はステップではなく、`manage_test_cases` の `test_start_mode` で決める。指定する値は左の列の名前。

| `test_start_mode` | 変換元の capabilities | MagicPodでの意味 |
|---|---|---|
| `with_clearing_app_info` | 指定なし※（Appiumの既定。セッションごとにアプリのデータが消える） | プロセス再起動＋アプリのデータ初期化 |
| `without_clearing_app_info` | `noReset: true`（前の状態を引き継ぐ前提なら `確認する`） | プロセス再起動 |
| `app_reinstall` | `fullReset: true` | アプリの再インストール |

※ iOS 実機だけは、指定なしでもアプリのデータが残る。テストが前の状態（ログイン済みなど）に頼っていなければ、そのまま `with_clearing_app_info` にする。頼っていれば `without_clearing_app_info` にする案を `確認する` で示す。

- `app`・`deviceName`・`platformVersion` などはテスト設定で指定する
- WebdriverIO は、既定では spec ファイル内のテストが1つのセッションを共有する。`wdio.conf.js` やフックに `reloadSession()` があるかを確かめる。なければ前のテストの状態を引き継いでいる可能性があるので `確認する`
- `autoGrantPermissions`（Android）：ステップは要らない（下の「権限ダイアログ」）
- `autoAcceptAlerts`（iOS）：許可ダイアログが出るかを端末で確かめ、出る場合は `if_visible` の分岐で許可する案を `確認する` で示す
- 権限ダイアログ：MagicPod は Android のテスト対象アプリの権限を初めから許可するので、ダイアログは出ない（iOS は許可しない）
  - 元のコードがダイアログで「許可」を押して先に進んでいるだけなら、そのステップは外し、報告書に書く
  - ダイアログが出ること・拒否したときの動きを確かめるのがテストの目的なら、テスト設定の「アプリ権限の自動許可」を「権限を自動許可しない」にする案を `確認する` で示す（[ヘルプ](https://support.magic-pod.com/hc/ja/articles/49398530208537)）

## 画面の操作

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| `click()` | `変換する` | `tap` | |
| `clear()` → `send_keys()` / `setValue()` | `変換する` | `input` | `input` は既定で上書き。`clear` のステップは不要 |
| `send_keys()` だけ / `addValue()` | `変換する` | `input` | 空でない可能性があれば `input_method: append` |
| `press_keycode()`、Enter などのキー | `変換する` | `input_key` | |
| `hide_keyboard()` | `変換する` | `hide_keyboard` | `try` で失敗を無視しているなら、入れずに実行し、次の操作がキーボードで隠れて失敗するときだけ入れる。iOSは「完了」などのキーがないと閉じられない |
| `driver.back()`（Android） | `変換する` | `tap_system_button`（`system_button_type: back`） | iOSは画面の戻るボタンを `tap` |
| 長押し（W3C Actions の down → pause → up、`mobile: longClickGesture`） | `変換する` | `long_tap` | `press_duration_ms` に元の長さ（指定しないと600） |
| 要素の rect から計算した位置のタップ | `変換する` | `tap_specified_position` | 要素に対する割合（%）に換算 |
| 画面の絶対座標のタップ | `確認する` | 対象の要素の `tap` | 何を押しているのかを端末で確かめる。端末の大きさで座標の意味が変わるため |
| ドラッグ＆ドロップ | `変換する` | `drag_and_drop` / `long_press_and_move_to` | |
| ピンチ | `変換する` | `pinch_out` / `pinch_in` | |
| `orientation` / `rotate` | `変換する` | `rotate` | アプリが向きを固定していると「Screen rotation cannot be changed …」で失敗する。元のテストも同じ端末では失敗している可能性がある（未確認）。失敗したら、外すか残すかをユーザーに確認する |
| ピッカーの操作 | `変換する` | `input_to_picker` | |
| スイッチの切り替え | `変換する` | `toggle_switch` | 元のコードが現在の状態を見ずにタップしているなら `tap` |
| 複数の指の操作 | `確認する` | `multi_touch_specified_position` | |
| 手書き・署名 | `確認する` | `freehand_swipe` | MCPから軌跡は描けない。人が画面で描く |

## スワイプとスクロール

座標と回数の組み立ては端末の大きさに依存するので、**何をしたいのか**（ある要素を出す、一番上に戻る、ページを送る）を読み取って置き換える。

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| 要素が見えるまでスワイプするループ（座標、`mobile: swipeGesture`、`UiScrollable.scrollIntoView`） | `変換する` | `swipe_to` | `limit` は最大のスワイプ回数。元の上限に合わせる。ループの後の「見つかった」の確認（`assert found`）は `assert_visible` にする。1回の移動量が違うので、届かなければ回数か速度を上げ、説明欄に書く |
| 端まで戻るループ（`mobile: scrollGesture` を false まで、`mobile: scroll` を数回） | `変換する` | `swipe_to`（端まで戻ったときにだけ見える要素が対象。例：一覧の見出し）＋その要素の `assert_visible` | 後で確認している要素が、戻る前から見えているなら対象にしない（端まで戻らずに成功する）。スワイプ前の画面で対象が見えていないことを確かめる。元の確認は残す。端でだけ見える要素がなければ `確認する` |
| 1回だけのスワイプ | `変換する` | `swipe` | 座標は画面に対する割合に換算 |
| 要素の上のフリック（カルーセルなど） | `変換する` | `flick` | |

iOS では、画面の外の要素がツリーから外れることがある。その場合は、スクロールした後の存在の確認（`assert_exists` / `assert_not_exists`）でも、スワイプが実際に動いたか（端まで戻ったか）を確かめられる（前の状態で、目標の確認だけが失敗する）。表示の確認に変えなくてよい。画面の外の要素がツリーに残るアプリでは使えない。

向きは**指を動かす向き**。下の内容を出すには上方向（`swipe_to` の `direction: top`、`swipe` の `direction: 0`）、上に戻るには下方向（`bottom`、`180`）。`mobile: scrollGesture` / `mobile: scroll` の `direction` は「内容を見に行く向き」なので逆になる。

## 要素の取得と確認

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| `assert el.is_displayed()` / `toBeDisplayed()` | `変換する` | `assert_visible`（iOSは `assert_exists` が安定） | 自作ヘルパーが `bool` を返していても、`assert` していれば確認ステップにする |
| `el.text == "x"` / `toHaveText` | `変換する` | `assert_equals_value` | |
| `"x" in el.text` | `変換する` | `assert_contains_value` | |
| 文字列で要素を探して表示を確認 | `変換する` | `assert_visible` | locator-mapping.md の「文字列で探す」 |
| 待つだけの行が、テストの最後の確認になっている | `変換する` | 確認ステップにする | あとから変わる文字（登録結果の表示、絞り込み後の件数など）は、確認ステップにすると変わる前に読んで失敗することがある。`wait_equals_value` などの `wait_*` を確認として残す |
| 存在の確認（`toExist()`、ヘルパー内で要素を取得するだけの行にコメントで「存在確認」とある） | `変換する` | `assert_exists` | |
| `is_enabled()` / `is_selected()` | `変換する` | `assert_enabled` / `assert_disabled` / `assert_selected` / `assert_not_selected` | |
| `get_attribute()` の確認 | `変換する` | `assert_attribute` | |
| 消えたことの確認 | `変換する` | `assert_invisible`（iOSは `assert_not_exists`） | |
| `elements[i]` | `変換する` | XPath の位置指定 | locator-mapping.md の「順番で選ぶ」 |
| 要素の数が n 個（`len(find_elements()) == n` / `size() == n`） | `変換する` | `(ロケーター)[n]` の `assert_exists` ＋ `(ロケーター)[n+1]` の `assert_not_exists`（n が0なら `[1]` の `assert_not_exists` だけ） | 否定の確認なので、n+1 個ある状態で `[n+1]` が要素に当たることを一度確かめる。画面の外の項目はツリーにないことがあるので、n 個が1画面に収まらなければ `確認する` |
| 一覧の全件を読んで確かめる | `確認する` | 件数分の確認、またはループ | 件数が固定かを聞く |
| 値を後で使う | `変換する` | `store_value_to_variable` | 実行ログで値が入ったことを確かめる |
| 計算 | `変換する` | `arithmetic_operation` | |
| 要素の大きさ・位置（`rect` / `size` / `location`）を操作の前後で比べる | `確認する` | 操作の前後で `store_attribute_to_variable`（Android は `bounds`）→ `assert_not_equals_variable` | 「変わった」ことは確かめられるが、大小や行き先までは見ない。変化後の状態まで見たいときは、操作の後に `assert_no_visual_diff` を足す案も示す（変化後の画面を期待値画像として承認しておける。端末ごとに期待値画像が要る。位置のずれは許容不一致率で調整する）。変数が空でも成功するので、実行ログで値を確かめる |
| 日時を書式つきで名前などに入れる（`datetime.now().strftime(...)`、`SimpleDateFormat`、`DateTimeFormatter` など） | `変換する` | `date_calculation`（元のコードと同じ書式を指定）→ `${変数}` を名前に入れる | 書式の書き方は MagicPod の日付書式に置き換える |
| 毎回ちがう値がほしいだけ（`time.time()`、`System.currentTimeMillis()`、`Date.now()`） | `確認する` | `store_current_second_based_unique_value_to_variable` → `${変数}` を名前に入れる | 値は年月日時分秒の14桁（例：`20261215191421`）。確かめられなくなること：値の形（桁数・書式） |
| 正規表現の確認 | `変換する` | `store_value_to_variable` → `store_reg_exp_match_to_variable` → `assert_contains_variable` | 合わなければ変数は空。合えば必ず含まれる文字列で確認する |
| 記録用のスクリーンショット | `変換する` | `take_screenshot`（省いてもよい） | |
| 画像の比較 | `確認する` | `assert_no_visual_diff` | 人が基準画像を承認するまで比較されずに成功する |
| `page_source` の検査 | `確認する` | 該当する要素の確認 | 何を確かめたいのかを聞く |

## 待機

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| `implicitly_wait`、次の操作対象の待機 | `変換する` | （省略） | 自動で待つ |
| 次の操作対象**ではない**ものを待つ（モーダルが消えるなど） | `変換する` | `wait_invisible` / `wait_not_exists` / `wait_visible` | 省くと切り替わる前の画面を読んで失敗する。`limit` は元の秒数 |
| 文字が出る・変わるまで待つ（`text_to_be_present_in_element`、`textToBePresentInElement`、`waitUntil` で文字を見る） | `変換する` | `wait_equals_value` / `wait_contains_value` | `limit` は元の秒数 |
| 属性の値が変わるまで待つ | `変換する` | `wait_attribute` | `limit` は元の秒数 |
| `time.sleep` / `driver.pause` | `変換する` | `wait_fixed_time` | 目的がわかれば条件の待機にする案を `確認する` で示す |

## アプリと端末の制御

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| `mobile: deepLink`、独自スキームの `driver.get` | `変換する` | `open_deep_link_android` / `open_deep_link_ios` | 対象がテスト対象アプリなら `app_type: app_under_test`。外部クラウドやクラウド実機では「指定なし」は使えない（[ヘルプ](https://support.magic-pod.com/hc/ja/articles/41262851938585)）。アプリのテストの途中で端末の Chrome / Safari を開くときは、web-app-project.md の前提（「Chromeの初回起動画面」のスキップ）と起動手順を使う |
| `background_app(n)` | `変換する` | `run_this_app_in_background` → `wait_fixed_time` → `run_this_app_in_foreground` | 秒数の欄はない。`-1` はバックグラウンド化だけ |
| テスト対象の `activate_app` / `terminate_app` | `変換する` | `run_this_app_in_foreground` / `launch_this_app` / `close_this_app` | |
| 別のアプリの起動・終了 | `変換する` | `launch_other_android_app` / `launch_other_ios_app` / `terminate_specified_android_app` / `terminate_specified_ios_app` | テスト対象アプリに戻るときは `run_this_app_in_foreground`（元の画面のまま戻る）。戻るまでは `${APP_PACKAGE}` が前面のアプリのパッケージになるので、アプリの要素は戻ってから使う |
| `install_app` | `確認する` | `install_other_android_app` / `install_other_ios_app` | ファイルは人が用意 |
| `set_location` | `変換する` | `set_geolocation` | |
| クリップボード | `変換する` | `set_value_to_clipboard` / `store_clipboard_value_to_variable` | |
| 画像の `push_file` | `確認する` | `push_image_to_device` | 画像の登録は人 |
| `shake` | `変換する` | `shake` | |
| `lockDevice` / `unlockDevice`（`lock` / `unlock`） | `確認する` | `tap_system_button`（`system_button_type: power`）を2回 | クラウドの Android 仮想端末は画面ロックの設定がなく、2回目でアプリに戻る（解除のスワイプは不要。Android 14 で確認）。PIN などがある端末では解除できない。iOS は未確認 |
| `setConnection` / `set_network_connection` / `mobile: setConnectivity` | `確認する` | クイック設定の機内モードを操作する（下の手順） | 失われること：Wi-Fi やモバイル通信「だけ」を切った状態（Bluetooth なども切れる） |
| 指紋・顔認証 | `確認する` | `pass_biometric_authentication` / `fail_biometric_authentication` | クラウドの仮想端末だけ。テスト設定で有効にする |
| 準備や確認のAPI呼び出し | `確認する` | `web_api` | |

### 機内モードで通信を切る手順

以下はAndroid 14 のクラウド仮想端末（英語）で確かめた手順。全てのOS・端末で動く保証がないため必ず実装を通じて確かめる。
通信を戻すときも同じ操作になるので、共有ステップの候補とする。

1. 画面の上端から下方向へ `swipe` を2回して、クイック設定を全部開く
2. `swipe_to`（`direction: right`、`limit: 3`）で機内モードのタイル（`accessibility id=Airplane mode`）を出す。クイック設定は前回開いたページから表示される
3. 状態の文字（`xpath=//android.widget.TextView[@text='Airplane mode']/following-sibling::android.widget.TextView[1]`）を `if_equals_value` で見て、切り替えが必要なときだけタイルを `tap` する → `statement_end`
4. `wait_equals_value` で `On`（戻すときは `Off`）になったことを確かめる
5. 戻るボタン（`tap_system_button` の `back`）を2回押して閉じる（1回ではクイック設定が小さくなるだけ）

## アラートとダイアログ

モバイルのコマンド一覧にアラート専用のコマンドはない。ネイティブのアラートは**出ている状態で `capture_ui` し、ボタンを `tap` する**。
続けて出る場合は、その数だけ取り込んで `tap` する。Android のアラートは出たまま取り込め、ボタンは `id=android:id/button1` のような ID で取れる。

| Appium | 判定 | MagicPod |
|---|---|---|
| ボタンの id を指定して押す（`android:id/button1` など） | `変換する` | `tap` |
| `switch_to.alert.accept()` / `dismiss()` | `変換する` | 肯定／否定のボタンを `tap`（どれかは端末で確かめる） |
| `mobile: alert`（`buttonLabel`） | `変換する` | そのボタンを `tap` |
| `switch_to.alert.text` の確認 | `変換する` | メッセージの要素を `assert_equals_value` |
| 出るかわからないダイアログ | `変換する` | `if_visible` の分岐 |
| アラートが出るまで待つだけのコード（`alertIsPresent`、`getAlertText` をくり返すヘルパー） | `変換する` | （省略）次のボタンの `tap` などが自動で待つ |

## WebView とコンテキスト切り替え

コンテキストを切り替えるステップはない。`capture_ui` を `enable_hybrid_app_scan: true` で取り込んだWebViewの要素は、使うステップで自動的に切り替わる。
取り込めない場合は [ヘルプ](https://support.magic-pod.com/hc/ja/articles/4408844115865) を案内する。

| Appium | 判定 | MagicPod | 注意 |
|---|---|---|---|
| WEBVIEW の出現待ち、`switch_to.context` | `変換する` | （省略） | 中の要素はWebViewの要素、外はネイティブの要素を使う |
| WebView内の要素の操作・確認 | `変換する` | 通常のコマンド | locator-mapping.md の「WebView」 |
| `driver.title` / `current_url` の確認 | `確認する` | ページ内の要素（見出し・ロゴ）の確認 | タイトルやURLを確かめるコマンドはない。「確かめられなくなること」に書く |
| WebView内のチェックボックス・選択欄 | `変換する` | `check_webview` / `uncheck_webview` / `select_webview` | |

## テストの構造

| コード | 判定 | MagicPod | 注意 |
|---|---|---|---|
| データ駆動 | `変換する` | データパターン（承認を得て作る） | 元のコードが「値が空なら入力しない」のように分岐する場合は、`if_not_equals_variable` の分岐にする |
| 前の共通処理 | `変換する` | 各テストケースの先頭に展開 | |
| 後の共通処理（アプリ内の状態を戻すだけ） | `変換する` | 開始方法でデータを消すなら省く | 「こう進める」に書く |
| `finally` や後の共通処理で、テスト後も残る状態を戻す（サーバーのデータ、端末の設定など） | `確認する` | 最後に展開 | 途中で失敗すると、戻すステップは実行されない。変換計画と説明欄に書く |
| 失敗時のスクリーンショット保存 | `変換する` | 不要 | 実行結果に画面が残る |
| OS以外の `if` | `変換する` | `if_*` → `otherwise` → `statement_end` | どちらを通ったかを実行ログで確かめる |
| `for` / `while` | `変換する` | `repeat_until_*` → `end_repeat`、または展開 | |
| `skip` / `@Disabled` | `確認する` | — | 変換するかを聞く |

## 変換できないもの（`変換しない`）

| Appium | 理由 |
|---|---|
| `execute_script` の任意のJavaScript、`mobile: shell` | ページのJavaScriptや端末のコマンドを実行するステップがない。中身が計算や文字の処理だけなら、`run_type_script_code` で代わりにできる（コマンド一覧にあるときは `確認する` で示す） |
| 通信の監視・モック | 通信に介入するコマンドがない |
| ログ・性能値の取得と確認（`get_log("logcat")`、Java の `manage().logs().get("logcat")` など） | 対応するコマンドがない |

## 確認が正しく働くかを確かめる

否定の確認と変数を使う確認は、要素の指定が間違っていても、変数が空でも成功することがある。作ったら一度だけ前提の状態を変えて（例：閉じる操作を一時的に外す）**失敗すること**を確かめ、元に戻して、確かめたことを説明欄に書く。

| 方法 | 向いている場面 | 手順 |
|---|---|---|
| A. 前の状態で、確認ステップだけを実行する | 操作の前の画面では成り立たないはずの確認（エラーメッセージなど） | 操作の手前まで実行する → `start_ref` と `end_ref` に確認ステップを指定して実行する → 失敗すればよい。確認やその手前のステップで変数を使う場合は使えない（途中からの実行では変数が空になり、関係のない理由で失敗する）。Bにする |
| B. 一時的なステップを足して状態を変える | 件数や「ない」ことの確認 | 状態を変えるステップを一時的に入れる（例：商品をもう1件追加） → 実行して失敗を確かめる → `edit_steps` で消す → 全体を最初から実行し直す |

- 端末の操作が少ないAを優先的に検討する
- 確認の代わりに残した `wait_invisible` などの `wait_*` も対象にする（時間内に条件を満たさなければ失敗する）
- 存在の確認が、対象がないときも成功しないかは、Aで調べられる
- WebViewの中の要素は、WebViewがない画面で確認を実行しない。成功した後のスクリーンショットと `inspect_locators`（`webview_index` を指定）で確かめる。画面が切り替わったことは、ネイティブ側の入れ物（例：`accessibility id=webview screen`）の確認で、失敗することを確かめられる。「ないこと」の確認は、同じWebViewが表示されている状態で、方法Bで確かめる

存在の確認と `swipe_to` は、成功しても何も確かめていない・動いていないことがある（例：エラー表示の入れ物が、エラーがないときもツリーにある。目標がスワイプ前から見えている）。成功した後に、スクリーンショット（`get_test_run` の `kind=screenshots`）かUIツリーで、意図した状態になったかを確かめる。意味がないとわかった確認は黙って残さず、直せなければ説明欄と報告書に書く。
