// デイリーテストレポートの集計
// 設定は URL の ?の後ろで受け取る:
//   store        記録の保存先（フルパス）
//   org          組織名
//   projects     プロジェクト名（カンマ区切り）
//   view         画像の種類：multi（合計＋表）／cards（カード）／single:<プロジェクト名>（プロジェクトごと）
//   now          今回の区切り（ISO 日時。同じレポートの画像を何枚か作るときは、全部に同じ値を渡す）
//   first_since  送った記録がまだないときの始まり（ISO 日時）
//   lang         画像とスレッドの文の言語：ja（省略したとき）／en
// ページに置く結果（run.sh がファイルにする）: result.json（期間・数字）、thread.txt（スレッドに返信する文）、pending_report.json（送れたら daily_report_state.json の reports の最後に足すもの）
const BATCH_LIST_URL = (org, p) => `https://app.magicpod.com/${org}/${p}/batch-runs/`;
const SCAN_DAYS = 14;

const normIso = (s) => s.replace(" ", "+").replace(/([+-]\d{2})(\d{2})$/, "$1:$2"); // +0900 → +09:00（URL で + が空白になったときも直す）
// 日本時間の日時の部品
function jstParts(ms) {
  const d = new Date(ms + 9 * 3600000);
  return { y: d.getUTCFullYear(), m: d.getUTCMonth() + 1, d: d.getUTCDate(), h: d.getUTCHours(), mi: d.getUTCMinutes(), s: d.getUTCSeconds() };
}
const pad = (n) => String(n).padStart(2, "0");
const label = (ms, lang = "ja") => { const p = jstParts(ms); return lang === "en" ? `${MP.mdOf("en", p.m, p.d)}, ${p.h}:${pad(p.mi)}` : `${p.m}/${p.d} ${p.h}:${pad(p.mi)}`; };
const jstIso = (ms) => { const p = jstParts(ms); return `${p.y}-${pad(p.m)}-${pad(p.d)}T${pad(p.h)}:${pad(p.mi)}:${pad(p.s)}+09:00`; };
const jstDay = (ms) => jstIso(ms).slice(0, 10);

function summary(a) {
  const o = {};
  for (const k of ["batch_runs", "runs_succeeded", "runs_failed", "runs_unresolved", "cases_succeeded", "cases_failed", "cases_unresolved", "rate"]) o[k] = a[k] ?? 0;
  o.rate = a.rate ?? null;
  return o;
}

// reported：送った一括実行の番号（プロジェクトごと。一括実行の番号はプロジェクトごとの通し番号なので、プロジェクトをまたいで混ぜない）
function pickUnsent(pdir, floor, now, reported) {
  const picked = new Set();
  for (const d of MP.dateRange(jstDay(floor), jstDay(now))) {
    const day = MP.loadJson(`${pdir}/days/${d}.json`);
    for (const [num, b] of Object.entries((day || {}).batch_runs || {})) {
      if (reported.has(+num) || MP.UNFINISHED.has(b.status)) continue;
      const st = Date.parse(b.start);
      if (floor <= st && st <= now) picked.add(+num);
    }
  }
  return picked;
}

// スレッドの文の決まった文言（lang ごと）
const THREAD_TEXT = {
  ja: {
    head: (p, rate, ok, ng, rv) => `**${p}**（成功率 ${rate}・成功 ${ok}回・失敗 ${ng}回${rv ? `・要確認 ${rv}回` : ""}）`,
    open: "・[一括実行の一覧を開く]",
    none: "失敗・要確認のテストはありませんでした",
    allOk: "すべて成功したプロジェクト：", idle: "一括実行がなかったプロジェクト：", sep: "、",
  },
  en: {
    head: (p, rate, ok, ng, rv) => `**${p}** (success rate ${rate}; test runs: ${ok} succeeded, ${ng} failed${rv ? `, ${rv} unresolved` : ""})`,
    open: "• [Open the batch run list]",
    none: "No failed or unresolved tests",
    allOk: "Projects where all tests succeeded: ", idle: "Projects with no batch runs: ", sep: ", ",
  },
};
function threadText(org, details, lang = "ja") {
  const T = THREAD_TEXT[lang];
  const lines = [];
  for (const [p, a] of details) {
    if (!(a.batch_runs && (a.runs_failed || a.runs_unresolved))) continue;
    const rate = a.rate === null ? "―" : `${a.rate.toFixed(1)}%`;
    lines.push(T.head(p, rate, a.runs_succeeded, a.runs_failed, a.runs_unresolved));
    lines.push(`${T.open}(${BATCH_LIST_URL(org, p)})`);
    lines.push("");
  }
  const ok = details.filter(([, a]) => a.batch_runs && !a.runs_failed && !a.runs_unresolved).map(([p]) => p);
  const idle = details.filter(([, a]) => !a.batch_runs).map(([p]) => p);
  if (!lines.length) lines.push(T.none);
  if (ok.length) lines.push(T.allOk + ok.join(T.sep));
  if (idle.length) lines.push(T.idle + idle.join(T.sep));
  return lines.join("\n").trim() + "\n";
}

function buildDaily() {
  const q = MP.params();
  const lang = MP.lang();
  for (const k of ["store", "org", "projects", "view"]) if (!q[k]) throw new Error(`設定 ${k} がありません`);
  const store = q.store.replace(/\/$/, ""), org = q.org;
  const names = q.projects.split(",").map((s) => s.trim()).filter(Boolean);
  const now = q.now ? Date.parse(normIso(q.now)) : Date.now();
  if (isNaN(now)) throw new Error(`now の日時が読めません: ${q.now}`);

  const stPath = `${MP.encPath(store)}/${encodeURIComponent(org)}/daily_report_state.json`;
  const st = MP.loadJson(stPath, { reports: [] });
  // 前回の送信は、プロジェクトごとに、そのプロジェクトを載せた最後のレポートから決める
  // （毎回対象のプロジェクトを選ぶので、前のレポートに載せなかったプロジェクトもある）
  const lastOf = (p) => { for (let i = st.reports.length - 1; i >= 0; i--) if (Object.prototype.hasOwnProperty.call(st.reports[i].batches || {}, p)) return st.reports[i]; return null; };
  const anyLast = st.reports.length ? st.reports[st.reports.length - 1] : null;
  const firstSince = q.first_since ? Date.parse(normIso(q.first_since)) : null;
  if (firstSince !== null && isNaN(firstSince)) throw new Error(`first_since の日時が読めません: ${q.first_since}`);
  // 始まり：そのプロジェクトの前回の送信（その時点でまだ動いていた一括実行も拾うため 1日前から）。
  // 一度も載せていないプロジェクトは first_since、なければ全体の最後の送信
  const startOf = (p) => {
    const L = lastOf(p);
    if (L) return { last: L, lastAt: Date.parse(L.sent_at), floor: Date.parse(L.sent_at) - 86400000 };
    if (firstSince !== null) return { last: null, lastAt: firstSince, floor: firstSince };
    if (anyLast) return { last: null, lastAt: Date.parse(anyLast.sent_at), floor: Date.parse(anyLast.sent_at) - 86400000 };
    throw new Error("送った記録（daily_report_state.json）がまだありません。first_since で始まりを指定してください");
  };
  // その回に MagicPod MCP サーバーから取り直した記録だけで作る（取り直していないプロジェクトがあれば止める）
  for (const p of names) MP.requireFresh(MP.pdirOf(store, org, p), p, now);
  const starts = new Map(names.map((p) => [p, startOf(p)]));
  const reportedOf = (p) => new Set(st.reports.flatMap((r) => (r.batches || {})[p] || []));
  const nowDay = jstDay(now);
  const periodOf = (ps) => {
    const lastAt = Math.min(...ps.map((p) => starts.get(p).lastAt));
    const sinceLast = ps.every((p) => starts.get(p).last);
    const label_ = lang === "en" ? `${label(lastAt, lang)} – ${label(now, lang)}${sinceLast ? " (since the last report)" : ""}`
      : `${label(lastAt)} 〜 ${label(now)}${sinceLast ? "（前回の送信以降）" : ""}`;
    return { lastAt, label: label_ };
  };

  const projects = [], details = [], sent = {};
  for (const p of names) {
    const { last, floor } = starts.get(p);
    const pdir = MP.pdirOf(store, org, p);
    const frm0 = [jstDay(floor), MP.addDays(nowDay, -SCAN_DAYS)].sort()[0];
    const picked = pickUnsent(pdir, floor, now, reportedOf(p));
    sent[p] = [...picked].sort((a, b) => a - b);
    const full = MP.aggregate(pdir, frm0, nowDay, { org, project: p, only: picked });
    details.push([p, full]);
    let prv = null;
    if (last && (last.batches[p] || []).length) {
      const lastFloor = [jstDay(Date.parse(last.sent_at) - SCAN_DAYS * 86400000), frm0].sort()[0];
      prv = summary(MP.aggregate(pdir, lastFloor, nowDay, { only: new Set(last.batches[p]) }));
      if (!prv.batch_runs) prv = null;
    }
    projects.push({ project: p, cur: summary(full), prev: prv, hasLast: !!last });
  }
  const total = (key) => {
    const rows = projects.map((x) => x[key]).filter(Boolean);
    if (!rows.length) return null;
    const sum = (k) => rows.reduce((s, r) => s + (r[k] || 0), 0);
    const ok = sum("runs_succeeded"), ng = sum("runs_failed"), rv = sum("runs_unresolved");
    return { runs_succeeded: ok, runs_failed: ng, runs_unresolved: rv, cases_unresolved: sum("cases_unresolved"), cases_succeeded: sum("cases_succeeded"), cases_failed: sum("cases_failed"),
      batch_runs: sum("batch_runs"), rate: ok + ng + rv ? MP.round1((ok / (ok + ng + rv)) * 100) : null };
  };
  // 前回との比べは、今回のプロジェクトがすべて前に載っていたときだけ（違うプロジェクトの組み合わせの合計どうしを比べない）
  const prevTotal = projects.every((x) => x.hasLast) ? total("prev") : null;
  const period = periodOf(names), periodLabel = period.label, lastAt = period.lastAt;
  const base = { org, lang, from: jstDay(lastAt), to: nowDay, periodLabel };
  const multi = { ...base, mode: "multi", projects, total: total("cur") || { runs_succeeded: 0, runs_failed: 0, runs_unresolved: 0, cases_unresolved: 0, cases_succeeded: 0, cases_failed: 0, batch_runs: 0, rate: null }, prevTotal };

  MP.emit("result", { period: periodLabel, total: multi.total, projects: Object.fromEntries(projects.map((P) => [P.project, P.cur])) });
  MP.emitText("thread", threadText(org, details, lang));
  MP.emit("pending_report", { sent_at: jstIso(now), batches: sent });

  if (q.view === "multi") return multi;
  if (q.view === "cards") return { ...multi, mode: "cards" };
  if (q.view.startsWith("single:")) {
    const P = projects.find((x) => x.project === q.view.slice(7));
    if (!P) throw new Error(`view のプロジェクトが projects にありません: ${q.view}`);
    const one = periodOf([P.project]);
    return { ...base, from: jstDay(one.lastAt), periodLabel: one.label, mode: "single", projects: [P] };
  }
  throw new Error(`view が読めません: ${q.view}`);
}
