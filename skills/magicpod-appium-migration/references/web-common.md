# モバイルWeb：共通の進め方

スマホのブラウザ（Chrome / Safari）でWebサイトを操作するAppiumのテストを変換するときに読む。SKILL.md の手順はそのまま使い、ここと、選んだ方（A は web-browser-project.md、B は web-app-project.md）に書いた点を読み替える。

## 変換先を決める（手順1）

MagicPodでモバイルWebをテストする方法は2つある。`list_projects` の `platform` で、使えるプロジェクトの種類を確かめてから聞く。

この表は変換計画にも添える。
| | A. ブラウザのプロジェクト（推奨） | B. モバイルアプリのプロジェクト |
|---|---|---|
| 動かし方 | PCのChromeで、スマホの画面サイズとユーザーエージェントを真似る（モバイルエミュレーション） | スマホの端末でブラウザ（Android は Chrome、iOS は Safari）を起動する |
| 本物の端末・ブラウザの確認 | 不可能（Safari特有の不具合は見つからない） | 可能 |
| Cookie・localStorage の読み書きや確認 | 可能 | 不可能 |
| URLの確認、進む、新しいタブ | 専用のコマンドがある | アドレスバーや Chrome の操作で代える |
| 実行の速さ | 速い | 遅い |
| 読むファイル | web-browser-project.md | web-app-project.md |

**変換先は、毎回この違いの表とヘルプページのURLを示して、ユーザーに確かめる。**URL：
https://support.magic-pod.com/hc/ja/articles/6468506561561

| 状況 | すること |
|---|---|
| 両方のプロジェクトが表示されている | 違いを示して選んでもらう |
| ブラウザのプロジェクトしかない | Aで進めてよいかを確認する |
| モバイルアプリのプロジェクトしかない | ブラウザのプロジェクトがあるか（権限や生成AI機能がOFFになっていないか）ユーザーに確認する。ブラウザのプロジェクトがない場合はBを案内し、変換できない操作を先に伝える |
| iOS（Safari）での確認が目的 | Bを案内する。Bが使えないときは、A（Chrome）にするか聞く。どちらも使わないなら止まる |

- 端末やブラウザでの動作そのものを確かめるためのテストは、Aでは代わりにならないことを伝える
- 変換先が決まったら、そのファイルを読む。もう一方は読まない

## コードの読み方（手順2）

| 変換元 | 読むところ |
|---|---|
| 開始のURL | `driver.get` / `browser.url`、`baseUrl`、定数。相対パスは `baseUrl` と組み合わせる |
| 前準備 | fixture、`@BeforeEach`、`beforeTest`。ページを開く処理、Cookie や localStorage を消す処理 |
| OSの分岐 | Android と iOS の違いがドライバーの設定だけなら、テストケースは分けない（機種はテスト設定で決まる） |
| ロケーター | Page Object、`By.*`、`@FindBy`、WebdriverIO の `$` / `$$` |

- 前のテストの状態が残る環境への対策は、web-browser-project.md / web-app-project.md を参照する。ステップにせず、変換計画の「こう進めるもの」に書く。最初の変換で、前の実行の状態が残らないことを確かめる
- JavaScript の実行（`execute_script` / `executeScript` / `browser.execute`）は、**何をしているか**で分ける（分け方は、選んだ方のファイルの表に従う）

## 変換計画（手順4）

「確認したいこと」の1行目は、必ず次の項目にする。

| # | 項目 |
|---|---|
| 1 | 変換先は A と B のどちらにするか（ヘルプ：https://support.magic-pod.com/hc/ja/articles/6468506561561 ） |

## ロケーター

| Appium（Web） | MagicPod |
|---|---|
| `By.id("x")`、`#x` | `id=x` |
| `By.className("x")`、`.x` | `css=.x` |
| CSSセレクタ、`[data-test="x"]` | `css=…` |
| XPath | `xpath=…` |
| `By.name("x")` | `css=[name="x"]` |
| リンクの文字（`By.linkText`、`=文字`） | `xpath=//a[normalize-space()="文字"]` |
| 一覧の n 番目（`find_elements(...)[0]`、`$$(...)[0]`） | `xpath=(//*[contains(concat(" ",normalize-space(@class)," ")," クラス名 ")])[1]` のように、位置まで書く |
| 要素の中の要素（`item.find_element`、`items[0].$()`） | 親の位置指定に子をつなげた XPath |

- 元のロケーターをそのまま使えるときは、自動で付いたロケーターに置き換えない
- Python の Appium では `By.ID` が使えず `#id` と書くことがある。意味は id の指定なので `id=` にしてよい

## 両方に共通すること（手順5・6）

- 状態によって出る要素（エラーメッセージ、バッジ、メニューの項目など）は、元のロケーターが CSS・id なら、付け替え（ui-handling.md）を主な方法にしてよい。付け替え先の条件は同じで、`id=root` のような外側の入れ物の `area(n)` が安全
- 共有ステップ・データパターン・共有UI・失敗の調べ方は、アプリと同じファイルを使う
- 説明欄と報告書には、どちらの方法で確かめたかを書く
