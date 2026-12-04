// 週次テストレポートの集計
// 設定は URL の ?の後ろで受け取る: store（記録の保存先・フルパス）、org、project、week_end（土曜の日付）、
//   data（ダッシュボードに入れるデータの範囲。full＝全部入れる〔省略したとき〕／numbers＝数字だけ）
//   lang（画像・ダッシュボード・データの中の決まった文言〔ヘルススコアの項目名・改善の目安・曜日〕の言語。ja〔省略したとき〕／en）
//   numbers のときは、テストケース名・AI 失敗分析のひと言・テストへのリンクを、データを作る段階で落とす
//   （dashboard_tests.json は空、weekly.json の tests は件数を数えるための kind と new だけ）。失敗・不安定なテストの件数は summary に入る
// ページに置く結果（run.sh がファイルにする）:
//   weekly.json            画像とダッシュボードに入れる値（テストケース名を含む）
//   analysis_targets.json  AI 失敗分析をまだ取っていない、失敗・不安定なテスト（失敗の多い順に最大10件）
//   dashboard_summary.json・dashboard_tests.json・dashboard_daily.json・dashboard_health.json  ダッシュボードのデータ
//   dashboard.html         HTML 1ファイル版のダッシュボード（データ入り。claude.ai がない環境向け。data=numbers ならテストケース名は入らない）
const TREND_WEEKS = 8, HEALTH_WEEKS = 4, MAX_ANALYSIS = 10;
// ヘルススコアの項目（キーと、言語ごとの名前）
const HEALTH_ITEMS = [
  ["executed_tests_percentage_score_for_batch", { ja: "実行されたテストの率", en: "Executed tests rate" }],
  ["success_or_unresolved_test_runs_percentage_score_for_batch", { ja: "成功率", en: "Success rate" }],
  ["shared_step_percentage_score", { ja: "共有ステップの率", en: "Shared steps rate" }],
  ["stable_locator_percentage_score", { ja: "安定したロケータの率", en: "Stable locators rate" }],
  ["num_of_test_cases_score", { ja: "テストケース数", en: "Number of test cases" }],
  ["long_test_cases_percentage_score", { ja: "長すぎないテストの率", en: "Not-too-long tests rate" }],
  ["num_of_members_score", { ja: "メンバー数", en: "Number of members" }],
];
const IMPROVEMENT_TEXT = {
  ja: {
    more_tests_for_batch: "一括実行するテストを {current}件 → {required}件",
    more_tests: "テストケースを {current}件 → {required}件",
    more_frequent_batch_runs: "一括実行を 週{current}回 → {required}回",
    more_shared_steps: "共有ステップを {current}個 → {required}個",
    more_members: "メンバーを {current}人 → {required}人",
  },
  en: {
    more_tests_for_batch: "Tests in batch runs: {current} → {required}",
    more_tests: "Test cases: {current} → {required}",
    more_frequent_batch_runs: "Batch runs per week: {current} → {required}",
    more_shared_steps: "Shared steps: {current} → {required}",
    more_members: "Members: {current} → {required}",
  },
};
const WEEKDAYS = { ja: ["月", "火", "水", "木", "金", "土", "日"], en: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] };
const LIST_SEP = { ja: "、", en: "; " };
const mdLabel = (s, lang = "ja") => MP.mdOf(lang, +s.slice(5, 7), +s.slice(8, 10));

function hint(item, lang = "ja") {
  const out = [];
  for (const imp of item.improvements || []) {
    const tpl = IMPROVEMENT_TEXT[lang][imp.type];
    const t = tpl ? tpl.replace("{current}", imp.current).replace("{required}", imp.required) : `${imp.type}: ${imp.current} → ${imp.required}`;
    if (!out.includes(t)) out.push(t);
  }
  return out.join(LIST_SEP[lang]);
}
const testRow = (c, kind, newCases) => ({
  kind, number: c.number, name: c.name, succeeded: c.succeeded, failed: c.failed, runs: c.runs, new: newCases.has(c.number),
  why: c.why || "", checked: c.why !== null, case_url: c.case_url ?? null, report_url: c.report_url ?? null, last_failed_run: c.last_failed_run,
  unresolved: c.unresolved || 0, review_url: c.review_url ?? null, last_unresolved_run: c.last_unresolved_run ?? null,
});

function compute(ctx, end) {
  const { pdir, org, project, first, generatedAt, lang } = ctx;
  const start = MP.addDays(end, -6);
  const agg = (s, e) => MP.aggregate(pdir, s, e, { org, project });
  const cur = agg(start, end), prev = agg(MP.addDays(start, -7), MP.addDays(end, -7));
  const prevKnown = !!first && first <= MP.addDays(start, -7);
  const prevSet = new Set(prev.cases_in_batch);
  const newCases = prevKnown ? new Set(cur.cases_in_batch.filter((n) => !prevSet.has(n))) : new Set();
  // 要確認のテスト（kind=unresolved）：週の最後の結果が要確認のまま（承認・エラーとするの判断待ち）のもの。AI 失敗分析は取らない
  const tests = [...cur.failed.map((c) => testRow(c, "failed", newCases)), ...cur.flaky.map((c) => testRow(c, "flaky", newCases)),
    ...cur.unresolved.map((c) => testRow(c, "unresolved", newCases))];

  const seen = new Set(), targets = [];
  for (const t of tests.filter((x) => x.kind !== "unresolved").sort((a, b) => b.failed - a.failed)) { // 安定ソート
    const key = `${t.number}-${t.last_failed_run}`;
    if (t.last_failed_run && !t.checked && !seen.has(key)) {
      seen.add(key);
      targets.push({ test_case_number: t.number, test_run_number: t.last_failed_run, name: t.name });
    }
  }

  const trend = [];
  for (let j = TREND_WEEKS - 1; j >= 0; j--) {
    const we = MP.addDays(end, -7 * j);
    const a = first && we >= first ? agg(MP.addDays(we, -6), we) : null;
    trend.push({ week_end: we, label: mdLabel(we, lang), rate: a && a.batch_runs ? a.rate : null,
      cases_succeeded: a ? a.cases_succeeded : null, cases_failed: a ? a.cases_failed : null, cases_unresolved: a ? a.cases_unresolved : null });
  }

  const hweeks = []; for (let j = HEALTH_WEEKS - 1; j >= 0; j--) hweeks.push(MP.addDays(end, -7 * j));
  const hdata = hweeks.map((d) => MP.loadJson(`${pdir}/health/${d}.json`));
  const latest = hdata[hdata.length - 1];
  const health = {
    weeks: hweeks.map((d, i) => ({ week_end: d, label: mdLabel(d, lang), score: hdata[i] ? hdata[i].score : null })),
    items: HEALTH_ITEMS.map(([k, n]) => ({
      key: k, name: n[lang], max: latest?.breakdown?.[k]?.max ?? null,
      values: hdata.map((h) => (h && h.breakdown && k in h.breakdown ? h.breakdown[k].value : null)),
      hint: latest && latest.breakdown && k in latest.breakdown ? hint(latest.breakdown[k], lang) : "",
    })),
  };
  const daily = [];
  for (let i = 0; i < 7; i++) {
    const d = MP.addDays(start, i), x = cur.daily[d];
    daily.push({ date: d, weekday: WEEKDAYS[lang][MP.weekdayMon0(d)], cases_succeeded: x.cases_ok, cases_failed: x.cases_ng, cases_unresolved: x.cases_rv, runs_succeeded: x.succeeded, runs_failed: x.failed, runs_unresolved: x.unresolved });
  }
  const pv = (k) => (prevKnown ? prev[k] : null);
  const data = {
    org, project, lang, week: { start, end }, generated_at: generatedAt,
    summary: {
      rate: cur.rate, prev_rate: pv("rate"), runs_succeeded: cur.runs_succeeded, runs_failed: cur.runs_failed,
      prev_runs_succeeded: pv("runs_succeeded"), prev_runs_failed: pv("runs_failed"),
      runs_unresolved: cur.runs_unresolved, prev_runs_unresolved: pv("runs_unresolved"),
      cases_unresolved: cur.cases_unresolved, prev_cases_unresolved: pv("cases_unresolved"),
      unresolved_tests: cur.unresolved.length, prev_unresolved_tests: prevKnown ? prev.unresolved.length : null,
      cases_succeeded: cur.cases_succeeded, prev_cases_succeeded: pv("cases_succeeded"),
      cases_failed: cur.cases_failed, prev_cases_failed: pv("cases_failed"), batch_runs: cur.batch_runs,
      prev_batch_runs: pv("batch_runs"), auto_runs: cur.auto_runs, flaky: cur.flaky.length,
      prev_flaky: prevKnown ? prev.flaky.length : null, new_in_batch: prevKnown ? newCases.size : null,
      cases_in_batch: cur.cases_in_batch.length, total_cases: cur.total_cases, failed_tests: cur.failed.length,
      health: latest ? latest.score : null, prev_health: hdata[hdata.length - 2] ? hdata[hdata.length - 2].score : null,
      batch_list_url: `https://app.magicpod.com/${org}/${project}/batch-runs/`,
    },
    trend, tests, health, daily,
  };
  return [data, targets.slice(0, MAX_ANALYSIS)];
}

function buildWeekly() {
  const q = MP.params();
  const lang = MP.lang();
  for (const k of ["store", "org", "project", "week_end"]) if (!q[k]) throw new Error(`設定 ${k} がありません`);
  const scope = q.data || "full";
  if (!["full", "numbers"].includes(scope)) throw new Error(`data は full か numbers にしてください: ${q.data}`);
  const end = q.week_end;
  if (MP.weekdayMon0(end) !== 5) throw new Error(`week_end は土曜日にしてください: ${end}`);
  const pdir = MP.pdirOf(q.store.replace(/\/$/, ""), q.org, q.project);
  const state = MP.loadJson(`${pdir}/state.json`, null);
  if (!state) throw new Error(`記録が見つかりません（store・org・project を確かめてください）: ${q.store}/${q.org}/${q.project}`);
  MP.requireFresh(pdir, q.project);  // その回に MagicPod MCP サーバーから取り直した記録だけで作る
  const p = (n) => String(n).padStart(2, "0"), j = new Date(Date.now() + 9 * 3600000);
  const generatedAt = `${j.getUTCFullYear()}-${p(j.getUTCMonth() + 1)}-${p(j.getUTCDate())}T${p(j.getUTCHours())}:${p(j.getUTCMinutes())}:${p(j.getUTCSeconds())}+09:00`;
  const ctx = { pdir, org: q.org, project: q.project, first: state.initial_from || null, generatedAt, lang };
  const [data, targets] = compute(ctx, end);

  // ダッシュボード用。記録が始まった週から、この週までの全部の週
  const first = state.initial_from || end;
  let we = MP.addDays(first, (5 - MP.weekdayMon0(first) + 7) % 7);
  if (MP.addDays(we, -6) < first) we = MP.addDays(we, 7);
  const dash = { summary: [], tests: [], daily: [], health: [] };
  for (; we <= end; we = MP.addDays(we, 7)) {
    const [d] = we === end ? [data] : compute(ctx, we);
    const base = { project: q.project, week_end: we };
    dash.summary.push({ ...base, ...d.summary, generated_at: data.generated_at });
    for (const t of d.tests) { const { checked, ...rest } = t; dash.tests.push({ ...base, id: `${we}-${t.kind}-${t.number}`, ...rest }); }
    for (const x of d.daily) dash.daily.push({ ...base, id: x.date, ...x });
  }
  // ヘルススコアは記録にある週を全部（フォルダの一覧は読めないので、end の2年前〜1年後の土曜を順に探す）
  const hfiles = [];
  for (let d = MP.addDays(end, -7 * 104); d <= MP.addDays(end, 7 * 52); d = MP.addDays(d, 7)) {
    const h = MP.loadJson(`${pdir}/health/${d}.json`);
    if (h) hfiles.push(h);
  }
  for (const h of hfiles) {
    HEALTH_ITEMS.forEach(([k, n], order) => {
      if (h.breakdown && k in h.breakdown) {
        const it = h.breakdown[k];
        dash.health.push({ project: q.project, id: `${h.end}-${k}`, week_end: h.end, item: n[lang], order, value: it.value, max: it.max, hint: hint(it, lang), score: h.score });
      }
    });
  }
  // 数字だけ：テストの一覧を落とす（画面で隠すのではなく、ファイルに入れない）
  for (const s of dash.summary) s.data_scope = scope;
  data.summary.data_scope = scope;
  if (scope === "numbers") {
    dash.tests = [];
    data.tests = data.tests.map((t) => ({ kind: t.kind, new: t.new }));
  }
  // HTML 1ファイル版のダッシュボード（claude.ai がない環境向け）：dashboard_standalone.html にデータを入れて dashboard.html として出す
  // データの中の「<」は < にして、ページの <script> を途中で閉じないようにする
  const tpl = MP.readText("dashboard_standalone.html");
  if (!tpl || !tpl.includes("/*__DATA__*/null")) throw new Error("dashboard_standalone.html が見つかりません（weekly.html と同じフォルダに置いてください）");
  const payload = { project: q.project, org: q.org, lang, scope, summary: dash.summary, tests: dash.tests, daily: dash.daily, health: dash.health };
  // ページの言語（<html lang>）も合わせる
  const html = tpl.replace('<html lang="ja">', `<html lang="${lang}">`).replace("/*__DATA__*/null", () => JSON.stringify(payload).replace(/</g, "\\u003c"));
  MP.emitText("dashboard", html, "text/html");
  MP.emit("weekly", data);
  MP.emit("analysis_targets", targets);
  for (const [k, rows] of Object.entries(dash)) MP.emit(`dashboard_${k}`, rows);
  return data;
}
