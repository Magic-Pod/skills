# ロケーターの対応

MagicPodのステップは、`capture_ui` で取り込んだ「UI」の中の要素（`uiId` + `uiElementId`）を参照する。**実際に画面を取り込み、Appiumが指していた要素を特定する。**

## ルール

- 候補が**1つに決まらない**ときは推測せず、ユーザーに確認する
- 作った・付け替えたロケーターは `inspect_locators` の verify モードで、1つの要素だけに当たることを確かめる
  - 例外：`data-test` 属性は取り込んだツリーに残らず、verify モードで「一致なし」になっても実行すると当たることがある。この場合は `execute_partial_steps` で実行して確かめる
- 元のコードの探し方を保つ
- 要素の名前は、ステップを作る前にわかりやすい名前に変える
- ロケーター `ai` は、ユーザーが望んだ場合以外は使わない
- AndroidとiOSの両方を変換するときは、OSごとにUIを分ける

## 対応

| Appium | MagicPod |
|---|---|
| `ACCESSIBILITY_ID` / `accessibility=` / `$('~x')` | `accessibility id=x` |
| `ID`（resource-id） | `id=…`（下の「resource-id」） |
| `XPATH` | `xpath=…` |
| `IOS_CLASS_CHAIN` | `-ios class chain=…` |
| `ANDROID_UIAUTOMATOR` | `xpath=`（下の表） |
| `IOS_PREDICATE` | `xpath=`（下の表） |
| `CLASS_NAME` | `xpath=//クラス名` |
| WebView内の `CSS_SELECTOR` | `css=…` |

### resource-id

- 取り込むと `id=${APP_PACKAGE}:id/x` の形になり、元のコードの `com.example:id/x` と見た目が違う。`${APP_PACKAGE}` はテスト対象アプリのパッケージ名に置き換わるので、元のコードと同じ探し方として扱ってよい。ただし、別のアプリ（端末の Chrome など）が前面のあいだは、そのアプリのパッケージになる
- resource-id にパッケージ名が付かないアプリ（クロスプラットフォームのフレームワークで付けた ID など）では、`id=${APP_PACKAGE}:id/x` は一致しない。`xpath=//*[@resource-id='x']` にする

WebdriverIO はセレクタの先頭で種類が決まる：`~x`（accessibility id）、`android=…`（UiSelector）、`-ios predicate string:…`、`-ios class chain:…`、`id=…`、`//…`（XPath）、WebView内の `#x` などは CSS。

## 文字列で探す

| 元の書き方 | MagicPod |
|---|---|
| `new UiSelector().text("x")` | `xpath=//*[@text="x"]` |
| `.textContains("x")` / `.textStartsWith("x")` | `xpath=//*[contains(@text,"x")]` / `//*[starts-with(@text,"x")]` |
| `.description("x")` | `accessibility id=x` |
| `.resourceId("p:id/x")` | `id=p:id/x` |
| `.className("c").instance(n)` | `xpath=(//c)[n+1]` |
| predicate `label == "x"` / `label CONTAINS "x"` | `xpath=//*[@label="x"]` / `//*[contains(@label,"x")]` |
| predicate の `AND` | XPath の `and` |

- 引用符を含む文字列は、XPath の引用符とぶつからないか確かめる
- `UiScrollable…scrollIntoView` はスクロール操作（command-mapping.md）
- 正規表現（`textMatches`、`MATCHES`）は `確認する`

### 部分一致で探しているとき

- 取り込んだ値に変わる部分（先頭のアイコンの文字、件数、選択状態など）があるときは、部分一致の XPath（`contains(@content-desc,'…')` など）を使う。`inspect_locators` で1つに決まることを確かめる（例：「Save」が「Saved items」にも当たらないか）
- 変わる部分がなく、1つに決まるなら、取り込んだ `accessibility id` の完全一致でよい（元のコードが部分一致でも、書く人の都合でそうしていることがある）
- 確認のステップは、元のコードが文言まで見ているなら完全一致にする（部分一致だと文言が変わっても成功してしまう）

## 順番で選ぶ

`find_elements()[i]` は、元のロケーターを XPath にして `(…)[i+1]` で囲む（例：`(//*[@content-desc="x"])[i+1]`、iOS は `@name`。ID なら `(//*[@resource-id="p:id/x"])[i+1]`）。`capture_ui` のロケーターは中身で探すことがあるので置き換える。表示順を確かめるテストで中身で探すと、順番が違っても成功してしまう。画面の外の項目はツリーにないことがあるので、端末で当たるかを確かめる。

## 親子をたどる

要素の中の要素は1つの XPath にまとめる。ID の付いた要素が入れ物で、文字は子にあることがある。値が空になったら子の要素を指す。

## WebView

`enable_hybrid_app_scan: true` で取り込む。付け替えは `edit_ui_elements` で `is_webview: true` を指定し、`id` / `css` / `xpath` を使う。確かめるときは `inspect_locators` に `webview_index` を指定する。スキャンは遅く不安定なため、必要な画面だけで使う。この取り込みでは、WebViewを囲むネイティブの入れ物が要素の一覧に出ないことがある。必要なら使っていない `area(n)` に付け替える（ui-handling.md の付け替えの方針に従う）。

端末の Chrome の中の要素を、ネイティブのコンテキストで resource-id や text で探しているコード（`resourceId("search-input")` など）は、WebView の中まで取り込み、WebView の要素の `id`（HTML の id）や XPath に置き換える。Chrome の画面ツリーでは、HTML の id が resource-id として見える。

## 変数で要素を指定する

ロケーターに変数（データパターンの列、`store_*` で保存した変数）を書ける。

| 用途 | ロケーター |
|---|---|
| データの値で要素を選ぶ | `accessibility id=${error_area}` |
| データの値の文字を探す | `xpath=//*[@text="${message}"]` |
| 前のステップで保存した値の文字を探す | `xpath=//*[@text="${商品名}"]` |

共有ステップのパラメーターは、ロケーターで直接使えない。共有ステップの最初で `store_fixed_value_to_variable`（値をパラメーターにする）で変数に入れ、ロケーターで `${変数}` を使う（例：選択肢を文字で選ぶ `//android.widget.CheckedTextView[@text='${カテゴリ}']`）。

## 安定したロケーターへの置き換え

より安定したロケーターがあれば提案してよいが、元のテストが確かめていることを変えない場合に限る。承認を得て、説明欄に元のロケーターを残す。
