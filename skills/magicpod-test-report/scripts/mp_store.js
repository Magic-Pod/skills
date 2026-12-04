// MagicPod の記録（references/collect.md の手順でためるデータ）を読んで、期間を指定して集計する
// HTML の中で読み込んで使う。ブラウザ（Chrome・Edge）を --allow-file-access-from-files で動かすと、記録のファイルを直接読める
//
// 記録の形（<記録の保存先>/<組織名>/<プロジェクト名>/ の下）:
//   days/<YYYY-MM-DD>.json   その日（日本時間）に始まった一括実行と、その中のテスト結果
//   health/<週の終わり>.json  週ごとのヘルススコア
//   cases.json               テストケース一覧
//   analysis.json            AI 失敗分析のひと言
//   state.json               どこまで取ったか
const MP = (() => {
  const MANUAL_METHODS = new Set(["gui"]);
  // まだ終わっていない一括実行。unresolved（MagicPod の画面では「要確認」。画像差分などで人の確認を待っている状態）は
  // 終わった一括実行として扱い、レポートに入れる（2026-11-25 変更。それまでは終わっていない扱いで、レポートに出なかった）
  const UNFINISHED = new Set(["running", "not-running", "queued"]);
  // テストの結果。成功・失敗・要確認の3つを数える（中断などは数えない）
  const REVIEW = "unresolved";
  const COUNTED = new Set(["succeeded", "failed", REVIEW]);
  const DAY = 86400000, JST_MS = 9 * 3600000;

  // ファイルを読む（ないときは def を返す）
  function readText(path) {
    try {
      const x = new XMLHttpRequest();
      x.open("GET", path, false);
      x.send();
      const t = (x.status === 200 || x.status === 0) && x.responseText ? x.responseText : null;
      if (t !== null) checkText(t, path);
      return t;
    } catch (e) { if (e && e.mpEncoding) throw e; return null; }
  }
  // 間違った結果を出さないための確かめ：UTF-8 で書かれていないファイル（文字化けのもと）は読まずに止める。
  // UTF-16（Windows の PowerShell 5.1 の Out-File の既定）は NUL が混ざり、Shift_JIS などは置き換え文字（U+FFFD）になる
  function checkText(t, path) {
    if (t.indexOf("\u0000") >= 0 || t.indexOf("\ufffd") >= 0) {
      const e = new Error(`文字コードが UTF-8 ではないファイルがあります（文字化けを防ぐため止めました）: ${decodeURIComponent(path)}。UTF-8（BOM なし）で書き直してください`);
      e.mpEncoding = true; throw e;
    }
  }
  // ファイルはあるのに JSON として読めないときは、空とみなさずに止める（壊れた記録から数字を作らない）
  function loadJson(path, def = null) {
    const t = readText(path);
    if (t === null) return def;
    try { return JSON.parse(t.replace(/^\ufeff/, "")); } catch (e) {
      throw new Error(`JSON として読めないファイルがあります（壊れているか、書きかけです）: ${decodeURIComponent(path)}`);
    }
  }

  // レポートは、その回に MagicPod MCP サーバーから取り直した記録だけで作る。
  // state.json の updated_at（取り込んだ時刻）が now から FRESH_HOURS 時間より前なら止める
  // （MCP につながらないまま、前の記録・見本・作ったデータでレポートを作らないため）
  const FRESH_HOURS = 6;
  function requireFresh(pdir, project, now = Date.now()) {
    const st = loadJson(`${pdir}/state.json`, null);
    const at = st && st.updated_at ? Date.parse(st.updated_at) : NaN;
    if (isNaN(at) || now - at > FRESH_HOURS * 3600000 || at - now > 600000) {
      throw new Error(`${project} の記録が、この回に MagicPod MCP サーバーから取り直されていません（最後の取り込み: ${st && st.updated_at ? st.updated_at : "なし"}）。` +
        "MagicPod MCP サーバーにつながっているかを確かめ、記録をためる手順（references/collect.md の手順1〜4）で記録を最新にしてから作り直してください");
    }
    return st;
  }

  // 日付（YYYY-MM-DD）の計算。すべて日本時間の暦日として扱う
  const addDays = (s, n) => new Date(Date.parse(s + "T00:00:00Z") + n * DAY).toISOString().slice(0, 10);
  const jstDate = (iso) => new Date(Date.parse(iso) + JST_MS).toISOString().slice(0, 10);
  const weekdayMon0 = (s) => (new Date(s + "T00:00:00Z").getUTCDay() + 6) % 7; // 月=0 … 日=6
  function* dateRange(a, b) { for (let d = a; d <= b; d = addDays(d, 1)) yield d; }
  const round1 = (v) => Math.round(v * 10 + 1e-9) / 10;

  // ファイルの場所を URL の形にする。encodeURI は # と ? をそのまま残す（# 以降がページ内の位置と読まれる）ので、それも直す
  const encPath = (s) => encodeURI(s).replace(/#/g, "%23").replace(/\?/g, "%3F");
  const pdirOf = (store, org, project) => `${encPath(store)}/${encodeURIComponent(org)}/${encodeURIComponent(project)}`;

  const dayCache = new Map();
  function loadDay(pdir, d) {
    const k = pdir + "|" + d;
    if (!dayCache.has(k)) dayCache.set(k, loadJson(`${pdir}/days/${d}.json`));
    return dayCache.get(k);
  }
  function loadCases(pdir) {
    const m = new Map();
    for (const c of (loadJson(`${pdir}/cases.json`, { cases: [] }).cases || [])) m.set(c.number, c);
    return m;
  }
  // 並べ方：開始日時 → 実行番号 → 成否 → 一括実行の番号
  const cmp = (a, b) => { for (let i = 0; i < 4; i++) { if (a[i] < b[i]) return -1; if (a[i] > b[i]) return 1; } return 0; };

  /** start〜end（日本時間の日付、両端を含む）を集計する。only に一括実行の番号の Set を渡すと、その一括実行だけを数える */
  function aggregate(pdir, start, end, { org = null, project = null, only = null } = {}) {
    const casesMeta = loadCases(pdir);
    const analysis = loadJson(`${pdir}/analysis.json`, {});
    let runs = 0, auto = 0, runOk = 0, runNg = 0, runRv = 0;
    const batchList = [];
    const daily = {};
    for (const d of dateRange(start, end)) daily[d] = { succeeded: 0, failed: 0, unresolved: 0, cases_ok: 0, cases_ng: 0, cases_rv: 0 };
    const perCase = new Map();
    for (const d of dateRange(start, end)) {
      const day = loadDay(pdir, d);
      if (!day) continue;
      for (const [num, b] of Object.entries(day.batch_runs || {})) {
        if (only && !only.has(+num)) continue;
        runs++;
        const item = { number: +num, start: b.start, method: b.method ?? null, status: b.status ?? null };
        if (org && project) item.url = `https://app.magicpod.com/${org}/${project}/batch-run/${num}/`;
        batchList.push(item);
        if (!MANUAL_METHODS.has(b.method)) auto++;
        for (const [cs, runNo, status] of b.tests || []) {
          if (!perCase.has(cs)) perCase.set(cs, []);
          perCase.get(cs).push([b.start, runNo, status, +num]);
          if (status === "succeeded") { runOk++; daily[d].succeeded++; }
          else if (status === "failed") { runNg++; daily[d].failed++; }
          else if (status === REVIEW) { runRv++; daily[d].unresolved++; }
        }
      }
    }
    const cases = [];
    for (const [num, results] of perCase) {
      const res = [...results].sort(cmp);
      const decided = res.filter((r) => COUNTED.has(r[2]));
      const final = decided.length ? decided[decided.length - 1][2] : "other";
      const nOk = res.filter((r) => r[2] === "succeeded").length;
      const nNg = res.filter((r) => r[2] === "failed").length;
      const ngs = res.filter((r) => r[2] === "failed");
      const lastNg = ngs.length ? ngs[ngs.length - 1] : null;
      const rvs = res.filter((r) => r[2] === REVIEW);
      const lastRv = rvs.length ? rvs[rvs.length - 1] : null;
      const meta = casesMeta.get(num) || {};
      const item = {
        number: num, name: meta.name ?? `#${num}`, final, succeeded: nOk, failed: nNg, unresolved: rvs.length, runs: res.length,
        last_unresolved_run: lastRv ? lastRv[1] : null, last_unresolved_batch: lastRv ? lastRv[3] : null,
        flaky: !!(nOk && nNg),
        last_failed_run: lastNg ? lastNg[1] : null, last_failed_batch: lastNg ? lastNg[3] : null,
        why: lastNg ? (analysis[`${num}-${lastNg[1]}`] ?? null) : null, // null＝まだ取っていない、""＝分析がなかった
      };
      if (org && project) {
        item.case_url = `https://app.magicpod.com/${org}/${project}/${num}/`;
        if (lastNg) item.report_url = `https://app.magicpod.com/${org}/${project}/batch-run/${lastNg[3]}/`;
        if (lastRv) item.review_url = `https://app.magicpod.com/${org}/${project}/batch-run/${lastRv[3]}/`;
      }
      cases.push(item);
    }
    // 日ごとの「テストケース単位」（その日の最後の結果）
    for (const d of dateRange(start, end)) {
      const last = new Map();
      for (const [c, results] of perCase) {
        for (const [s, , status] of [...results].sort(cmp)) {
          if (COUNTED.has(status) && jstDate(s) === d) last.set(c, status);
        }
      }
      daily[d].cases_ok = [...last.values()].filter((v) => v === "succeeded").length;
      daily[d].cases_ng = [...last.values()].filter((v) => v === "failed").length;
      daily[d].cases_rv = [...last.values()].filter((v) => v === REVIEW).length;
    }
    const byFail = (a, b) => (b.failed - a.failed) || (a.number - b.number);
    return {
      start, end, batch_runs: runs, auto_runs: auto,
      batch_list: batchList.sort((a, b) => (a.start < b.start ? -1 : a.start > b.start ? 1 : 0)),
      test_runs: { succeeded: runOk, failed: runNg, unresolved: runRv },
      runs_succeeded: runOk, runs_failed: runNg, runs_unresolved: runRv,
      cases_succeeded: cases.filter((c) => c.final === "succeeded").length,
      cases_failed: cases.filter((c) => c.final === "failed").length,
      cases_unresolved: cases.filter((c) => c.final === REVIEW).length,
      // 成功率＝成功 ÷（成功＋失敗＋要確認）。要確認も分母に入れる（2026-11-25 ユーザー決定）
      rate: runOk + runNg + runRv ? round1((runOk / (runOk + runNg + runRv)) * 100) : null,
      cases_in_batch: [...perCase.keys()].sort((a, b) => a - b),
      failed: cases.filter((c) => c.final === "failed").sort(byFail),
      flaky: cases.filter((c) => c.flaky).sort(byFail),
      // 要確認のまま残っているテスト（期間の最後の結果が要確認。あとで成功・失敗になったものは入らない）
      unresolved: cases.filter((c) => c.final === REVIEW).sort((a, b) => (b.unresolved - a.unresolved) || (a.number - b.number)),
      daily,
      total_cases: casesMeta.size || null,
    };
  }

  // URL の ?key=value を読む
  const params = () => Object.fromEntries(new URLSearchParams(location.search));
  // レポートの言語（URL の lang=ja／en。省略したときは ja）。画像・文・ダッシュボードの決まった文言をこれで切り替える
  const LANGS = ["ja", "en"];
  function lang() {
    const l = params().lang || "ja";
    if (!LANGS.includes(l)) throw new Error(`lang は ja か en にしてください: ${l}`);
    return l;
  }
  // 日付の表示（YYYY-MM-DD → ja「11/13」・en「Nov 13」）
  const MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const mdOf = (l, m, d) => (l === "en" ? `${MONTHS_EN[m - 1]} ${d}` : `${m}/${d}`);

  // 結果を、Chrome の --dump-dom で取り出せる形でページに置く（画面には出ない）。run.sh がファイルに書き出す
  function emit(id, obj) {
    const s = document.createElement("script");
    s.type = "application/json";
    s.id = "out:" + id;
    s.textContent = JSON.stringify(obj, null, 1).replace(/<\//g, "<\\/");
    document.body.appendChild(s);
  }
  function emitText(id, text, type = "text/plain") {
    const s = document.createElement("script");
    s.type = type;
    s.id = "out:" + id;
    s.textContent = text.replace(/<\//g, "<\\/");
    document.body.appendChild(s);
  }
  // エラーを画面と結果の両方に出す（画像が真っ白にならないように）
  function fail(msg) {
    document.body.innerHTML = `<pre style="font-size:20px;color:#BF2B39;padding:32px;white-space:pre-wrap">${String(msg).replace(/[&<]/g, (c) => ({ "&": "&amp;", "<": "&lt;" }[c]))}</pre>`;
    emit("error", { error: String(msg) });
    document.title = "h=400";
  }

  return { MANUAL_METHODS, UNFINISHED, REVIEW, encPath, loadJson, readText, requireFresh, FRESH_HOURS, addDays, jstDate, weekdayMon0, dateRange, round1, pdirOf, aggregate, params, lang, MONTHS_EN, mdOf, emit, emitText, fail };
})();
