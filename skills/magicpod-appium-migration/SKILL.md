---
name: magicpod-appium-migration
description: Converts Appium test code (Python / Java / WebdriverIO) into MagicPod test cases with the MagicPod MCP Server, for both mobile app tests and mobile web tests. It reads the code, shows a conversion plan with the points that need your decision, and after you approve, creates the steps in MagicPod and runs them to check. Use when asked, for example, "convert my Appium tests to MagicPod", "migrate these Appium tests to MagicPod", or "recreate these Appium tests in MagicPod". / Appium のテストコード（Python / Java / WebdriverIO）を、MagicPod MCP Server を使って MagicPod のテストケースに変換する。スマホアプリとモバイルWeb（スマホのブラウザで開くサイト）のテストに対応する。コードを読んで変換計画と確認したい点を示し、承認を得てから MagicPod でステップを作り、実行して確かめる。「Appium のテストを MagicPod に変換して」「この Appium テストを MagicPod に移行して」「Appium のテストを MagicPod で作り直して」などで使う。
license: MIT
---

# Appium → MagicPod 変換

AppiumのテストをMagicPodのテストケースとして作り直す。

| Appiumテストの種類 | 変換先 | 読むもの |
|---|---|---|
| スマホアプリ（ネイティブ／ハイブリッド） | モバイルアプリのプロジェクト | この SKILL.md と、下の参照ファイル |
| モバイルWeb（スマホのブラウザで開くサイト） | A. ブラウザのプロジェクト（モバイルエミュレーション）／B. モバイルアプリのプロジェクト（端末のブラウザ。AndroidはChrome、iOSはSafari） | この SKILL.md に加えて、[references/web-common.md](references/web-common.md) と、変換先に応じて [A](references/web-browser-project.md) か [B](references/web-app-project.md) |
| PCブラウザ | 未対応 | — |

## 出力の言語

- ユーザーへの返事・質問・レポート・作るファイル・MagicPod などに書き込む文言（テストケース名・コメント・説明欄など）は、すべて**ユーザーの言語**で書く。ユーザーの言語は、ユーザーが書いたメッセージの言語で決める（英語で頼まれたら英語）。
- このファイル・references・テンプレートが日本語で書かれていても、それにつられて日本語で出さない。見出し・表の列名・決まった文言も、ユーザーの言語に訳して使う。
- ユーザーが言語を指定したときは、それに従う。MagicPod にすでにある名前（テストケース名・コマンド名・画面の表示など）を引くときは元の表記のまま書き、必要なら訳を添える。
- ヘルプセンターのリンクは、英語のユーザーには英語版（`/hc/en-us/articles/{ID}`）、日本語のユーザーには日本語版（`/hc/ja/articles/{ID}`）を案内する。

## 必要なもの

- MagicPod MCPサーバーに接続されていること
- 変換元のAppiumのコード（テストと、そこから呼んでいる Page Object・共通設定）
- 変換先のMagicPodの組織・プロジェクト（アプリはモバイルアプリのプロジェクト、モバイルWebは選んだ変換先のプロジェクト）
- テスト設定（アプリはテスト対象アプリを指定したもの、モバイルWebは、選んだ方のファイル（web-browser-project.md か web-app-project.md）に書いたもの）

## 参照ファイル

| ファイル | いつ読むか |
|---|---|
| [references/web-common.md](references/web-common.md) | テストの種類がモバイルWebのとき |
| [references/web-browser-project.md](references/web-browser-project.md) | モバイルWebの変換先がAのとき |
| [references/web-app-project.md](references/web-app-project.md) | モバイルWebの変換先がBのとき。アプリのテストの途中で端末のブラウザを開くとき |
| [references/command-mapping.md](references/command-mapping.md) | 手順3で、各操作を分類するとき |
| [references/locator-mapping.md](references/locator-mapping.md) | 手順3・5で、ロケーターを決めるとき |
| [references/shared-steps-and-variables.md](references/shared-steps-and-variables.md) | 手順4・5で、共有ステップ・データパターン・共有変数・作成順を決めるとき |
| [references/plan-template.md](references/plan-template.md) | 手順4で、変換計画を書くとき |
| [references/report-template.md](references/report-template.md) | 手順6で、報告書を書くとき |
| [references/ui-handling.md](references/ui-handling.md) | 手順2・5で、共有UIを決める・取り込む・編集するとき |
| [references/mcp-notes.md](references/mcp-notes.md) | MagicPod MCPのエラーや思わぬ動きに当たったとき |
| [references/subagents.md](references/subagents.md) | 手順4でユーザーがサブエージェントを使うことを選んだとき |

## 共通ルール

- 推測で進めない。変換方法が一つに決まらないものはユーザーに確認してから進める
- 認証情報・機密情報・個人情報は書かない、受け取らない
- コードを読めばわかることを聞かない
- ユーザーはこのskillの作成者ではないため、プロンプト内用語を使うことはできるだけ避ける
- 変換元のコードは、ユーザーの指示がない限り変更しない
- 説明欄・コメント・報告書では、エミュレーターやシミュレーターのことを「端末」と呼ぶか機種名を書く
- 同じ手順でのツール呼び出しが3回失敗したらユーザーに報告する（端末の空き待ちは例外。mcp-notes.md）

## 手順

### 0. MagicPod MCPの接続を確認する

まずMagicPod MCPのツール（`list_organizations`）が使えるかを確認する。
使えない場合は、そこで作業を止め、ユーザーに次を表示する。

- 「MagicPod MCP Server が接続されていないようです。」と伝える
- ヘルプセンターの [MagicPod MCPサーバー](https://support.magic-pod.com/hc/ja/articles/46186888063769) を案内する
- 設定した後は、AIツールを再起動し、新しいセッションでもう一度依頼してもらう

`list_organizations` は使えるが目的の組織やプロジェクトが出てこない場合は、権限がないか、生成AI機能が無効になっている可能性がある。その場合、ユーザーに次を表示する。

- ヘルプセンターの [生成AI関連の機能を利用する](https://support.magic-pod.com/hc/ja/articles/47267166313497) を案内する

### 1. 入力を確認する

#### テストの種類を見分ける

接続設定（capabilities）を読み、テストの種類を以下の表で判定する。

| 接続設定やコード | 判定 |
|---|---|
| `app`、`appPackage`、`bundleId` / `appium:bundleId` がある | アプリ（対象） |
| `browserName` があって `app` がなく、`platformName` が Android / iOS | モバイルWeb（対象。web-common.md参照） |
| `browserName` があって、`platformName` が macOS / Windows / Linux | PCブラウザ（未対応） |
| `appPackage` / `bundleId` がブラウザアプリ（`com.android.chrome`、`com.apple.mobilesafari`）で、テストの中身がサイトの操作 | モバイルWeb（対象。web-common.md参照） |
| `app` などがあり、テストの途中で端末のブラウザ（Chrome / Safari）を開いてサイトを操作する | アプリ（対象）。ブラウザの部分は web-app-project.md の起動手順と要素の扱いを使う（Android は Chrome、iOS は「iOS の Safari」）。アプリに戻るときは `run_this_app_in_foreground` |

- テストの種類がこのskillの変換対象外の場合、「この判定で合っているか」とユーザーに尋ねる
  - 全てのテストが未対応の場合、ここで止める
  - 一部のテストが未対応の場合、変換可能なテストだけを変換計画に入れ、残りは `変換しない`（理由：未対応）に並べる
- アプリ内の画面で WEBVIEW コンテキストに切り替える操作がある場合、「ハイブリッドアプリ」として扱う
- アプリとモバイルWebのテストが混ざっている場合は、変換先のプロジェクトが違うため、先にどちらを変換するかを聞き、1回の依頼では片方だけを扱う

テストの種類の判定とその根拠（ファイル名・行番号・値）は、変換計画に必ず書くためメモしておく。

#### 基本設定を確認する

次のことがわからなければユーザーに聞く。
ただし、一覧（`list_projects`・`list_test_settings`・`list_test_cases`）や変換元のコードから**1つに絞れる値は、先に聞かずに**変換計画へ「（推定）」を付けて入れ、「確認したいこと」で承認と一緒に確かめる。

- テストの種類（設定がファイル内にない、食い違うなどで、見分けられなかった場合）
- 変換対象のファイルとテスト（ファイル全体か、特定のテストか）
- 変換するOS（Android / iOS / 両方）
- 変換先のMagicPod組織名・プロジェクト名。「MagicPodのURLを貼ってもらえば取り出せる」と伝える
- 新しいテストケースを作るフォルダ。`list_test_cases` で一覧を示して選んでもらう
  - 推奨はルートに新しくフォルダを作る。新規フォルダ名は「Appium移行」をベースに重複しない名前にする
- 新しいテストケースを作るか、既存のテストケースに追加するか。**既存のテストケースは、許可なく書き換えない**
- 変換するテストの数。**1回の依頼で変換するのは20テストまで**（データで作られるテストは展開後の数）。超える場合は、どこで区切るかを決めてもらう（推奨案はファイル単位）
- 使うテスト設定。`list_test_settings`（`include_private: true`）で一覧を示して選んでもらう。以降の `manage_device`（action=`start`）の `test_settings_number` にこの番号を指定する
  - OSとアプリが、変換元の capabilities（`app`・`appPackage`・`bundleId`）と合っているかを確かめる。合うテスト設定がなければ、アプリのアップロードとテスト設定の作成をユーザーに依頼して止まる

同じテストの変換が済んでいる場合（説明欄に同じ変換元を書いたテストケースがある）は、ユーザーに次を表示する。
- すでに存在するテストの格納場所・件数
- 新しく作るか、既存のテストを修正するか尋ねる

### 2. コードを読み、手順を展開する

テスト1件ごとに、**変換するOSで実際に実行される操作**を上から順に並べる。Appiumのコードは操作が複数のファイルに分かれているので、テストのファイルだけを読んで済ませない。

- 前後の共通処理（pytest の fixture / `conftest.py`、JUnit の `@BeforeEach` / `@AfterEach` や基底クラス、`wdio.conf.js` と Mocha のフック）を展開する。ドライバーの生成と終了は、ステップではなく開始方法とテスト設定にあたる
- Page Object とヘルパー関数は、呼ばれている部分だけを中身に展開する。ロケーターは定義元（Java の `@AndroidFindBy` / `@iOSXCUITFindBy`、定数、getter）までたどる
- OSの分岐（`is_ios` / `isIOS` / `driver.isIOS` など）は、変換するOSで通る側だけを残す。分岐はロケーターを組み立てる関数の中にある場合もある
- 待機や、`try` で失敗を無視している操作は、**なぜあるのか**を読み取る
  - MagicPod は自動で待機するため、次のステップの対象を待つだけなら不要
  - 「モーダルが閉じてから一覧を読む」「開いたままのメニューを戻るボタンで閉じる」のような回避策は残す
- 元のコードの確認が、テストの名前の意図より弱いとき（例：並び順のテストで先頭の1件だけを見ている）は、そのまま写したうえで、報告書の「元のコードで気づいたこと」に書く
- 次の箇所に印を付ける（手順4で提案するため）
  - 2つ以上のテストに出てくる同じ操作の並び。途中に確認が入るテストがあれば、そこで区切る
  - 1つのテストの中で、値だけを変えて3回以上くり返す操作
  - 同じ手順をデータだけ変えて実行している箇所（`parametrize`、`@ParameterizedTest`、配列から `it` を作る）
- 入れ物（エリアや画面のルート要素）があることだけを確かめている箇所は、対象がないとき（エラーがないとき等）も入れ物が存在して、失敗しないことがある。質問にはせず、手順4の「こう進める」に「端末で確かめ、問題があれば相談する」と書いて、端末で確かめる
- テストどうしの順序の依存と、各テストがデータを作る・変える・消すのどれにあたるかを記録する
- 共有UIにする画面と、どの状態で取り込むかを決める（ui-handling.md）

### 3. 各操作を分類する

command-mapping.md を使って、各操作を `変換する` / `確認する` / `変換しない` に分ける。ロケーターは locator-mapping.md を見る。

- 対応表は目安。`start_session` の応答のコマンド一覧（Available commands）を正とする
- `変換しない` と判定する前に、一覧に使えるコマンドがないか確かめる。あれば `確認する` として提案する
- 対応表のコマンドが一覧にない場合は、そのコマンドを使わず `確認する` にする
- `assert_with_ai` は推奨案にしない。ほかの方法で同じことができない場合に限り、選択肢の一つとして示してよい

コマンド一覧をまだ受け取っていなければ、変換先のプロジェクトの既存のテストケースで `start_session` を呼んで取得してよい（そのテストケースは編集しない）。テストケースが1件もなければ、計画は対応表で判定してその旨を書き、手順5で最初のテストケースを作ったときに一覧で見直す。判定が変わるものがあれば、作る前に伝える。

### 4. 変換計画を示して確認をもらう

ステップを作る前に、plan-template.md の形式で示して確認をもらう。

質問は一度にまとめる。この Skill や対応表で進め方が決まっているものは「こう進める」に書き、本当に決まっていない点だけを質問する。推奨案がMagicPodの画面での作業を前提にしているときは、その項目が実際にあるかをヘルプセンター（`find_help_center_article`）で確かめる。

1. 作成するテストケースの一覧（名前・作成先フォルダ・開始方法）と手順の概要
   - 名前：テストの表示名があればそれ（`@DisplayName`、`describe名_it名`）。なければ関数名と docstring から日本語の名前の案を作り、`TC01` のような番号は先頭に残す
   - 開始方法：変換元の capabilities に合わせる（command-mapping.md の「開始方法」）
2. 作成する順序（作る → 変える → 消す）
3. `確認する` の項目：置き換えの案、**その案にした理由**、**置き換えると確かめられなくなること**
4. `変換しない` の項目：ファイル名・行番号・理由
5. 共有ステップの提案（名前の案つき）
6. データパターンの提案
7. 共有変数の突き合わせ結果（一致／表記揺れの疑い／未登録）。パスワード・トークンなど秘密の値は、ステップやデータパターンに直接書かず、シークレット共有変数を提案する
8. 両方のOSを変換する場合：OSごとにテストケースを分けるか（推奨）、1つにまとめるか
9. 作るテストケースが10件以上で、サブエージェントに対応しているエージェントなら、サブエージェントを使うか（違いを示して選んでもらう）

手順1で推定した値は、「確認したいこと」に並べる。

ユーザーの確認が終わるまで次の手順に進まない。

### 5. MagicPodでステップを作る

**作業の前と最後に確かめることのリスト**

- [ ] 開始方法を設定したか
- [ ] `start_session` のたびに、テスト設定の番号を指定して `manage_device`（start）を呼んだか
- [ ] 要素の名前変更とロケーター追加を、ステップを作る前に済ませたか
- [ ] ロケーターが元のコードと同じ探し方になっているか
- [ ] ステップで使う要素に、意味のわかる名前を付けたか（`area(7)` のような自動の名前のままにしない）
- [ ] 置き換えたまとまりの前に、意図を書いたコメントを置いたか
- [ ] 否定の確認などは、一度失敗することを確かめたか
- [ ] 次のセッションに移る前に、端末を `terminate` したか

手順4で合意した順序で、テストケースを1つずつ作る。1件終えるごとに、1行で状況を伝える（例：「TC03 完了（#26）。次は TC04」）。1件に時間がかかるときは、途中でも短く伝える。

`save_as_shared=True` で取り込んだ共有UIは、画面名と `uiId` の一覧を手元に控える。`edit_ui_elements` でIDが変わったら一覧も直す。

1. `manage_test_cases`（action=`create_test_case`）で作成する。1件ずつ順に呼ぶ
2. `manage_test_cases`（action=`update_test_case`）で開始方法（`test_start_mode`）を設定する。「アプリを起動」のステップは足さない
3. `start_session` を呼んで、ステップを作り、確かめる（下の「画面単位のくり返し」）
4. `read_test_case` で最終的なステップを読み直してから、説明欄を仕上げる：変換元（例：`対応元: tests/test_login.py › test_login_success`）、端末で調べて決まったこと、元のコードにないステップとその理由、確かめられなくなること
   - 変換元の関数名は記憶で書かず、`grep -n "def test_"` などでコードから拾う
   - データパターンを使うテストケースでは、「`${…}` はデータパターンの列」と書く（画面では共有変数と見分けがつかないため）

画面単位のくり返し：

1. `start_session` → `read_test_case`。`ref` は `start_session` のたびに変わる。呼ぶ予定の共有ステップは `search_shared_steps` で検索しておく。**同じテストケースを作っている間は `start_session` を呼び直さない**（401などで必要な場合を除く）。
2. `manage_device`（action=`start`）で端末を起動する。起動には数分かかることがある。バックグラウンドの処理になったら、待つ間に、画面の取り込みが要らないステップ（コメント、取り込み済みの共有UIを使うステップ）を `edit_steps` で入れておく（実行は起動の完了後）。2件目以降で共有UIと共有ステップがそろっていれば、全ステップを入れてよい
3. 対象の画面まで `execute_partial_steps` で進め、`capture_ui` で取り込む。同じ画面の共有UIがあれば、それを使う。端末を起動しただけではアプリは起動しないため、ステップがまだないテストケースは、先に `comment` を1つ足して実行してから取り込む
4. 変換元のロケーターに対応する要素を特定し、名前変更とロケーター追加をまとめて済ませる。ステップで使う要素は、わかりにくい名前（`area(n)`、`=III`、`1(2)` など）なら変える。元のロケーターが画面にあるか、1つに決まるかは `inspect_locators`（`search_keyword`、または `locator_type` と `locator` の指定）で確かめられる
5. 使うコマンドの定義を `get_command_definition` で取得する
6. `edit_steps` でステップを追加する
7. `execute_partial_steps` で実行する。失敗したら原因を調べて直す
8. 次の画面に進んだら 3 に戻る

- ロケーター `ai` は推奨案にしない。ほかの方法で同じことができない場合に限り、選択肢の一つとして示してよい
- 座標操作・ループ・アプリ制御を別の形に置き換えたまとまりの前には、`comment` で元のコードとの対応を書く（例：`// 商品が見えるまで上にスワイプする（元のコード：座標スワイプを最大5回くり返す）`）。そのまとまりを共有ステップにする場合は、共有ステップの説明欄に書けば、コメントは要らない
- 計画で「端末で確かめ、問題があれば相談する」とした項目は、端末で確かめて、元の確認内容を保てる代わりの方法が見つかれば、相談せずにそれで作り、報告書の「端末で確かめたこと」に書く。保てないときは相談する
- 作成中に変換の範囲が変わったら（端末でできない操作を外したなど）、テストケース名・説明欄・報告書の内訳も直す
- データパターンがあるテストケースは、作成中は `data_indexes` で1行だけを使い、最後に全行を通す
- 共有ステップは、承認を得たものだけを、テストケースの中で端末で通してから `create_shared_step` で切り出す
- 最後に、テストケース全体を最初から実行して成功することを確かめる。端末は次のテストケースに持ち越せないため `manage_device`（action=`terminate`）で終了する
- 通しの実行が通ったら、`edit_steps`（operation=`save_history`）を1回呼び、`history_message` に変換したことと変換元を書く（1行目がタイトル。例：「Appium から変換（対応元: tests/test_login.py › test_login_success）」。2行目以降に、元のコードと変えた点があれば短く）。編集は自動で保存されるが、履歴には「Edited by MCP server」としか残らないため。編集のたびには呼ばない（`edit_steps` の `operation` に `save_history` がない古い MCP サーバーでは飛ばし、報告で、MCP サーバーを最新版に更新すれば変更の理由を履歴に残せることをユーザーに伝える）

作るテストケースが10件以上のとき（データパターンの行は数えない）は**進捗メモのファイル**を作り、作業のたびに更新する（共有UIと要素のID、共有ステップの番号、テスト設定の番号、ユーザーと決めたこと、終わったテストケース）。

### 6. 結果を報告する

結果は報告書のファイルに書き出し、チャットには要点だけを返す。

- ファイル名：`magicpod-appium-migration_YYYY-MM-DD.md`。指定がなければ変換元のフォルダ（`conftest.py`・`pom.xml`・`wdio.conf.js` がある場所）に置く。
- 見出しと表の形は [references/report-template.md](references/report-template.md) に合わせる
- チャットには、ファイルの場所、件数の内訳、手作業、特に伝えたい点（3〜5個）だけを書く