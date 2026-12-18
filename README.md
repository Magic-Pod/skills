# MagicPod Agent Skills

[English](#english) | [日本語](#日本語)

---

## English

This repository provides official [Agent Skills](https://agentskills.io/) for MagicPod.
Please use them with the [MagicPod MCP Server](https://support.magic-pod.com/hc/en-us/articles/46186888063769).
The skills describe how to create, review, and maintain tests in MagicPod. AI agents such as Claude Code follow these steps as they work, so you can automate your tests more efficiently and with fewer back-and-forth messages than with the MCP Server alone.

### Skills

| Skill | What it does |
|---|---|
| `magicpod-smoke` | Designs smoke tests for the core features of your app through a short conversation, creates them as test cases in MagicPod, and checks that they run |
| `magicpod-test-design` | Picks the important E2E scenarios from a development spec, based on risk and what MagicPod can automate, and creates them as test cases in MagicPod. Then it lists the test cases, shared steps, and scenarios left out of automation, and can save the lists as a file such as Excel |
| `magicpod-playwright-migration` | Converts your Playwright tests into MagicPod browser test cases. It first shows a conversion plan and asks about anything that cannot be converted as is, then creates the test cases and checks that they run |
| `magicpod-appium-migration` | Converts your Appium tests (Python, Java, or WebdriverIO) for mobile apps and mobile web into MagicPod test cases. It first shows a conversion plan and asks about anything that cannot be converted as is, then creates the test cases and checks that they run |
| `magicpod-test-review` | Reviews your test cases against 10 criteria (purpose, stability, readability, and maintainability) and writes a report. If you want, it fixes the findings in a new branch |
| `magicpod-test-organization` | Suggests how to clean up test case names, folders, and labels, and how to turn duplicated steps into shared steps. This makes tests easier to find and run |
| `magicpod-failure-investigation` | Finds out why tests failed in a batch run and sorts each failure into app bug, spec change, Flaky, or environment, with evidence. |
| `magicpod-flaky-test-fix` | Finds tests that sometimes pass and sometimes fail in your run history, finds the cause, and suggests fixes. If you agree, it fixes them in a branch and checks they are stable |
| `magicpod-test-speedup` | Reads the run logs to find the steps that take the most time, and suggests changes in a table, using the command names from the MagicPod command list. If you agree, it applies the changes and checks how much time they save |
| `magicpod-trial` | Guides your MagicPod free trial, from preparation before it starts to the summary for your internal report. It fits the advice to browser or mobile apps, suggests checks that help you evaluate MagicPod, and points out checks you may have missed. Notes are kept in `MAGICPOD_TRIAL.md` for your team. Works without the MCP Server before the trial starts |
| `magicpod-health-score` | Checks your project's health score and suggests what to do, in order of priority, to reach green or stay green. For new projects, it also plans the first 3 months |
| `magicpod-to-redmine` | Files the failed tests in a batch run as Redmine issues. If an open issue for the same test already exists, it adds a note instead of creating a new one. For Redmine setup and settings, see [docs/magicpod-to-redmine.md](docs/magicpod-to-redmine.md) (Japanese) |
| `magicpod-batch-run-excel` | Puts the results of a batch run into one Excel file and PDF: a list of all test cases, and for each test case the steps as run, screenshots, and errors. It gets the data from the MagicPod MCP Server, or reads the test report PDFs exported from the MagicPod screen (an Enterprise plan feature, needs Python 3). It can also make a report every day for new batch runs (Mac only) |
| `magicpod-test-report` | Saves your batch run results as a record on your computer and makes daily and weekly reports from it: a summary image to post to Slack each business day, and a weekly summary image and dashboard with the success rate, failed, flaky, and unresolved tests, and the health score breakdown (Mac only, needs Chrome or Edge) |

### Requirements

- A MagicPod account
- MagicPod MCP Server set up

Planning a MagicPod free trial? `magicpod-trial` works without a MagicPod account or the MCP Server before the trial starts, so you can install it and prepare for the trial first. Connect the MCP Server once the trial starts.

References:

- [MagicPod MCP Server](https://support.magic-pod.com/hc/en-us/articles/46186888063769)
- [Setting Up MagicPod MCP Server](https://support.magic-pod.com/hc/en-us/articles/62605396709273)

### Install

#### Claude Code

```
/plugin marketplace add Magic-Pod/skills
/plugin install magicpod-skills@magicpod
```

#### Claude Desktop / Web (Chat, Cowork)

1. Go to **Customize > Plugins**, choose to add a marketplace, and enter `Magic-Pod/skills`
2. Install the "MagicPod Skills" plugin

Skills require a paid Claude plan.

#### Other agents (Codex, Grok Build (formerly Cursor), etc.)

```bash
npx skills add Magic-Pod/skills
```

### Usage

After installing, ask your AI agent something like:

```
Create smoke tests for this app in MagicPod
```

### Update

New skills and updates are not always added to your AI agent automatically. If a skill in the list above is not available, update with the steps below, then start a new conversation (session).

#### Claude Code

```bash
claude plugin marketplace update magicpod
claude plugin update magicpod-skills@magicpod
```

Then restart Claude Code.

To get updates automatically, turn on auto-update for the `magicpod` marketplace in the **Marketplaces** tab of `/plugin`.

#### Claude Desktop / Web (Chat, Cowork)

In **Customize > Plugins**, open the "…" menu of the "MagicPod Skills" plugin and choose **Check for updates**. If an update is available, click **Update**.

#### Other agents (Codex, Grok Build (formerly Cursor), etc.)

```bash
npx skills update
```

To only check whether updates are available, run `npx skills check`.

If you added the skills by asking your AI agent, ask it again, for example: "Install the latest skills from Magic-Pod/skills". If the new skill does not appear, restart the app.

#### Tip: update on a schedule

If your AI agent can run scheduled tasks, add a task like "Every Monday, check Magic-Pod/skills and add or update the skills". You will always have the latest skills.

### Contact

This repository does not accept issues. For questions or requests, please use the [MagicPod contact form](https://magicpod.com/en/contact/).

### License

[MIT](LICENSE)

---

## 日本語

本リポジトリでは、MagicPod 公式の [Agent Skills](https://agentskills.io/) を提供しています。
[MagicPod MCP Server](https://support.magic-pod.com/hc/ja/articles/46186888063769) と組み合わせてご利用ください。
スキルには、MagicPod でのテストの作成や見直し、日々の運用の進め方がまとめられています。Claude Code などの AI エージェントがこの進め方に沿って作業するため、MCP Server だけを使う場合よりも、少ないやり取りで効率よくテスト自動化を進めていただけます。

### 含まれるスキル

| スキル | できること |
|---|---|
| `magicpod-smoke` | アプリの核心機能を確かめるスモークテストを対話的に設計し、MagicPod にテストケースとして作成して動作確認します |
| `magicpod-test-design` | 開発仕様書から E2E テストのシナリオを抽出し、リスクと MagicPod で自動化できるかを踏まえて重要なものを選び、MagicPod にテストケースとして作成します。作成後は、テストケース・共有ステップ・自動化対象外の一覧をまとめ、Excel などのファイルにも出力できます |
| `magicpod-playwright-migration` | Playwright のテストを MagicPod のブラウザテストケースに変換します。先に変換計画を示し、そのままでは変換できない点を確認してから作成し、動作を確かめます |
| `magicpod-appium-migration` | Appium のテスト（Python / Java / WebdriverIO）を、スマホアプリとモバイルWebの両方について MagicPod のテストケースに変換します。先に変換計画を示し、そのままでは変換できない点を確認してから作成し、動作を確かめます |
| `magicpod-test-review` | テストケースを10の観点（目的・安定性・可読性・メンテナンス性）でレビューし、レポートにまとめます。希望すれば、指摘の修正を新しいブランチ上で行います |
| `magicpod-test-organization` | テストケース名・フォルダ・ラベルの整理や、重複したステップの共有ステップ化を提案します。テストを探しやすく、実行しやすくなります |
| `magicpod-failure-investigation` | 一括実行で失敗したテストの原因を調べ、アプリの不具合・仕様変更・Flaky・環境などに根拠つきで分類します |
| `magicpod-flaky-test-fix` | 実行履歴から、成功したり失敗したりする不安定なテストを見つけ、原因と直し方を示します。了承すればブランチ上で直し、安定したかを確かめます |
| `magicpod-test-speedup` | 実行ログから時間がかかっているステップと原因を見つけ、MagicPod のコマンド一覧の名前で改善案を表にまとめます。了承すれば修正を適用し、どれだけ短くなったかを確かめます |
| `magicpod-trial` | MagicPod の無料トライアルを、始める前の準備から社内報告用のまとめまで案内します。ブラウザ・モバイルアプリに合わせて、評価に役立つ確認を提案し、抜けていそうな確認を知らせます。メモはチームで共有できる `MAGICPOD_TRIAL.md` に残します。トライアル前は MCP Server がなくても使えます |
| `magicpod-health-score` | プロジェクトのヘルススコアを確認し、グリーンに上げる・保つための改善策を優先順位つきで提案します。導入したばかりなら、最初の3か月の進め方も設計します |
| `magicpod-to-redmine` | 一括実行で失敗したテストを Redmine のチケットとして起票します。同じテストの未完了チケットがあれば、新しく作らずに注記として追記します。Redmine 側の準備や設定は [docs/magicpod-to-redmine.md](docs/magicpod-to-redmine.md) を参照してください |
| `magicpod-batch-run-excel` | 一括実行の結果を、全テストケースの一覧と、テストケースごとの実行した手順・画面キャプチャ・エラーにして、1つの Excel と PDF にまとめます。データは MagicPod MCP Server から取るか、MagicPod の画面から出力したテストレポートの PDF（エンタープライズプランの機能。Python 3 が必要）から読みます。新しい一括実行を毎日レポートにすることもできます（Mac のみ） |
| `magicpod-test-report` | 一括実行の結果をパソコンに記録としてため、デイリーと週次のレポートを作ります。営業日ごとに Slack に送るサマリー画像と、成功率・失敗・不安定・要確認のテスト・ヘルススコアの内訳をまとめた週次のサマリー画像とダッシュボードです（Mac のみ。Chrome か Edge が必要） |

### 前提

- MagicPod のアカウント
- MagicPod MCP Server のセットアップ

MagicPod の無料トライアルを検討中なら、`magicpod-trial` はトライアル前でも、MagicPod のアカウントや MCP Server なしで使えます。先にインストールしてトライアルの準備を進め、トライアルが始まったら MCP Server をつないでください。

参考：

- [MagicPod MCPサーバー](https://support.magic-pod.com/hc/ja/articles/46186888063769)
- [MagicPod MCPサーバーのセットアップ手順](https://support.magic-pod.com/hc/ja/articles/62605396709273)

### インストール

#### Claude Code

```
/plugin marketplace add Magic-Pod/skills
/plugin install magicpod-skills@magicpod
```

#### Claude Desktop / Web（チャット・Cowork）

1. **カスタマイズ > プラグイン** から追加を選び、マーケットプレイスとして `Magic-Pod/skills` を追加します
2. 表示された「MagicPod Skills」プラグインをインストールします

スキルの利用には Claude の有料プランが必要です。

#### その他のエージェント（Codex、Grok Build（旧Cursor）など）

```bash
npx skills add Magic-Pod/skills
```

### 使い方

インストール後、AI エージェントに次のように頼んでください。

```
このアプリのスモークテストを MagicPod に作って
```

### 更新

スキルの追加や更新は、AI エージェントに自動で反映されないことがあります。上の一覧にあるスキルが使えない場合は、次の手順で更新してから、新しい会話（セッション）を始めてください。

#### Claude Code

```bash
claude plugin marketplace update magicpod
claude plugin update magicpod-skills@magicpod
```

続けて Claude Code を再起動します。

自動で更新したい場合は、`/plugin` の **Marketplaces** タブで `magicpod` マーケットプレイスの自動更新をオンにしてください。

#### Claude Desktop / Web（チャット・Cowork）

**カスタマイズ > プラグイン** で「MagicPod Skills」プラグインの「…」メニューを開き、**アップデートを確認** を選びます。アップデートがあれば **更新** を押します。

#### その他のエージェント（Codex、Grok Build（旧Cursor）など）

```bash
npx skills update
```

更新があるかだけ確認したい場合は `npx skills check` を実行します。

AI エージェントに頼んでスキルを入れた場合は、「Magic-Pod/skills から最新のスキルを入れて」のように、もう一度頼んでください。新しいスキルが表示されない場合は、アプリを再起動します。

#### ヒント：定期的に更新する

AI エージェントに定期実行の機能がある場合は、「毎週月曜に Magic-Pod/skills を確認して、スキルを追加・更新する」といったタスクを登録しておくと、常に最新のスキルを使えます。

### お問い合わせ

このリポジトリでは Issue を受け付けていません。ご質問・ご要望は [MagicPod お問い合わせフォーム](https://magicpod.com/contact/) からお問い合わせください。

### ライセンス

[MIT](LICENSE)
