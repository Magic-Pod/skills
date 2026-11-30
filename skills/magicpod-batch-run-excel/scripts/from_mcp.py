"""MCP で集めた一括実行のデータ（作業フォルダ）を Excel にする。
手順は「テスト実行ログ（test_run_log）」から作るので、実行したときの手順になる
（実行のあとにテストケースが編集されていても、ずれない）。

使い方: python -I from_mcp.py <作業フォルダ W> <出力 .xlsx> [ja|en]

作業フォルダの中身（SKILL.md の手順で作る）。作業フォルダは、実行パターン（ブラウザ・端末）ごとに1つ:
  runs.json         {"org", "project", "batch_run_number", "browser"（実行パターンのブラウザ・端末。省略可）,
                     "runs": [list_batch_run_test_runs の各行。データ駆動のテストは、データパターンごとに1行にして
                              "data_pattern_number" を付ける]}
  <キー>            テスト実行ごとのファイル名。<テストケース番号>-<テスト実行番号>、データ駆動なら
                    <テストケース番号>-<テスト実行番号>-p<データパターン番号>（例 4-120-p2）。run_key() を参照
  logs/<キー>.log    test_run_log の「[番号] コマンド(...)」の行（時刻つきのままでよい）
  cases/<キー>.json  {"summary", "summary_by", "updated_at"（この3つは SHOW_SUMMARY が True のときだけ使う。省略可）,
                     "failed": [{"step_number", "message"}],
                     "step_text": {"<手順番号>": "文言"}（省略可。表にないコマンドの言い換え）}
  cases/<キー>.steps.json  実行したときのテストケース（get_test_run の kind=steps）の
                     [{"command", "step_number", "disabled"・"just_under_else_parts"・"params"・"step_param_names"
                     （あるときだけ。params は shared_step の行と step_param_names のある行だけ）}]。省略可。ログに出ない
                     「条件分岐終わり」「繰り返し終わり」「その他の場合」の行を補うのと、引数のある共有ステップの
                     パラメータ名（公式 PDF の「ClickTarget: Home」）を出すのに使う
  shots.tsv         <キー> <手順番号> <img/ファイル | - | ERR>（タブ区切り）
  img/              キャプチャ
"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report_xlsx import build  # noqa: E402

JST = timezone(timedelta(hours=9))
STATUS = {"succeeded": "ok", "failed": "failed", "aborted": "aborted", "unresolved": "unresolved", "running": "running"}
STEP_LINE = re.compile(r"\[(\d+(?:\.\d+)*)\]\s+(.*)$")

# ログのコマンド名 → 画面の文言（ヘルプセンター「コマンド一覧」と公式 PDF の書き方に合わせる）
# {0} {1} は引数（[ ] は外す）。表にないコマンドはログのまま出し、最後に一覧を表示する
# 日本語の {0} 前後の空白は、読みやすさのために書いてある。出力では ja_fill が公式 PDF の文字に合わせて詰める
WORDS = {
    "ja": {
        "openBrowser": {"app_reinstall": "ブラウザを開く(プロセス再起動)",
                        "without_clearing_app_info": "ブラウザを開く(初回のみプロセス再起動)"},
        "navigateToUrl": "{0} に遷移", "click": "{0} をクリック",
        "assertVisible": "UI要素 {0} が表示されているか確認",
        "input": "{0} に {1} とテキスト入力", "storeValueToVariable": "変数 {1} に {0} の値を保存",
        "assertEqualsValue": "UI要素 {0} の値が {1} と一致するか確認",
        "selectNewWindow": "新しいタブ・ウィンドウを選択", "webApi": "Web APIコール {method} {url}",
        "ifExists": "UI要素 {0} が存在する場合", "ifContainsVariable": "変数 {0} の値が {1} を含む場合",
        "assertWithAi": "AIで確認：{0}",
        "shared": "共有ステップ\n{0}",
        # 以下は公式 PDF レポートの書き方に合わせた
        "storeFixedValueToVariable": "変数 {0} に {1} という固定値を保存",
        "repeatUntilEqualsVariable": "変数 {0} の値が {1} と一致するまで繰り返す",
        "arithmeticOperation": "四則演算: 変数 {0} に {2} {op} {3} の計算結果を保存",
        "outputToLog": "{0} をログに出力",
        "assertEqualsVariable": "変数 {0} の値が {1} と一致するか確認",
        "assertContainsValue": "UI要素 {0} の値が {1} を含むか確認",
        "takeScreenshot": "{0} という名前で画面キャプチャを取得",
        "storeCurrentSecondBasedUniqueValueToVariable": "変数 {0} に現在時刻を元に生成したユニークな値を保存",
        "ifVisible": "UI要素 {0} が表示されている場合", "ifEqualsVariable": "変数 {0} の値が {1} と一致する場合",
        "assertUrl": "URLが {0} と一致するか確認",
        "clickAndDownload": "{0} をクリックしてファイルダウンロード",
        "assertFileDownloaded": "ファイル {0} がダウンロードされたことを確認",
        "uploadFile": "{0} をクリックしてアップロード: アセットファイル: {file}",
        "inputKeyBrowser": "{keys} をキーボードキー入力",
        "dateCalculation": "日時計算: 変数 {var} に {when} の {what} を保存",
        "otherwise": "または、 {0}",
        "assertExists": "UI要素 {0} が存在するか確認", "check": "{0} にチェックを入れる",
    },
    "en": {
        "openBrowser": {"app_reinstall": "Open browser by process restart",
                        "without_clearing_app_info": "Open browser by first-time-only process restart"},
        "navigateToUrl": "Navigate to URL {0}", "click": "Click {0}",
        "assertVisible": "Assert UI element {0} is visible",
        "input": "Input {1} to {0}", "storeValueToVariable": "Store value of {0} in variable {1}",
        "assertEqualsValue": "Assert value of UI element {0} equals {1}",
        "selectNewWindow": "Select new tab/window", "webApi": "Web API call {method} {url}",
        "ifExists": "If UI element {0} exists", "ifContainsVariable": "If value of variable {0} contains {1}",
        "assertWithAi": "Assert with AI : {0}",
        "shared": "Shared step\n{0}",
        # 以下は get_test_case_detail の英語の手順（human_readable_steps）の書き方に合わせた
        "storeFixedValueToVariable": "Store fixed value {1} in variable {0}",
        "repeatUntilEqualsVariable": "Repeat until value of variable {0} equals {1}",
        "arithmeticOperation": "Arithmetic operation: Store {2} {op} {3} to variable {0}",
        "outputToLog": "Output {0} to log",
        "assertEqualsVariable": "Assert value of variable {0} equals {1}",
        "assertContainsValue": "Assert value of UI element {0} contains {1}",
        "takeScreenshot": "Take screenshot with name {0}",
        "storeCurrentSecondBasedUniqueValueToVariable": "Store a unique value generated based on the current time in variable {0}",
        "ifVisible": "If UI element {0} is visible", "ifEqualsVariable": "If value of variable {0} equals {1}",
        "assertUrl": "Assert URL equals {0}",
        "clickAndDownload": "Click and download {0}",
        "assertFileDownloaded": "Assert file {0} download is completed",
        "uploadFile": "Click {0} and upload asset file: {file}",
        "inputKeyBrowser": "Input keyboard key for {keys}",
        "dateCalculation": "Date calculation: {what} {when} to variable {var}",
        "otherwise": "Otherwise, {0}",
        "check": "Check {0}", "assertExists": "Assert UI element {0} exists",
    },
}
# AI による要約を出すか（既定は出さない）。True にするときは、cases/<キー>.json に get_test_case_detail の
# summary（ai_generated_summary.text）と updated_at も入れる。要約が実行後に更新されていれば注意書きも出る
SHOW_SUMMARY = False
NOTE = {
    "ja": "手順・画面キャプチャ・結果は実行したときのもの（実行ログから作成）。AIによる要約だけは今のテストケースのもので、実行後（{u}）に更新されています。",
    "en": "Steps, screenshots and results are from the run itself (built from the test run log). Only the AI summary reflects the current test case, which was updated after the run ({u}).",
}
CLAUDE_SUMMARY = {"ja": "Claudeによる要約", "en": "Summary by Claude"}
CURRENT_SUMMARY = {"ja": "（現在のテストケースの要約です）\n", "en": "(Summary of the current test case)\n"}
# 条件分岐の行の印（公式 PDF は「条件分岐」）。条件の結果は公式 PDF に無いので出さない
IF_TAG = {"ja": "条件分岐", "en": "Conditional branch"}
# 繰り返しの行の印（公式 PDF は「繰り返し 1」「繰り返し 2」…）
LOOP_TAG = {"ja": "繰り返し {k}", "en": "Repeat {k}"}
# ログに出ない「終わり」の行（kind=steps の statement_end / else から補う。公式 PDF にはある）
END_TEXT = {"ja": {"if": "条件分岐終わり", "repeat": "繰り返し終わり", "else": "その他の場合"},
            "en": {"if": "End branch", "repeat": "End loop", "else": "Otherwise"}}
TIME = {"ja": "%Y年%m月%d日 %H:%M:%S", "en": "%Y-%m-%d %H:%M:%S"}
UNKNOWN = []
OPS = {"plus": "+"}  # 四則演算の演算子（ログで確かめたものだけ）
# 日時計算（dateCalculation）の言い換え。公式 PDF で確かめた組み合わせだけ（ほかは表にないコマンドとして扱う）
DATE_WHAT = {("MPD-DATE-FNS-FORMAT", "LL"): {"ja": "月", "en": "Month"},
             ("MPD-DATE-FNS-FORMAT", "dd"): {"ja": "日", "en": "Day of month"},
             ("MPD-LAST-DAY-OF-MONTH", "dd"): {"ja": "月末日", "en": "Last day of month"}}
DATE_WHEN = {"0,0,0,0,0,0,0": {"ja": "現在", "en": "now"}, "0,0,1,0,0,0,0": {"ja": "1週間後", "en": "in 1 week"}}
KEY_OR_COMMAND = {"ja": "ControlまたはCommand", "en": "Control or Command"}


def split_args(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "[{(":
            depth += 1
        elif ch in "]})":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def unbr(a):
    """[ ] を外す。[名前,値] のように値を渡す UI 要素は、公式 PDF と同じ「名前(値)」にする"""
    if not (a.startswith("[") and a.endswith("]")):
        return a
    parts = split_args(a[1:-1])
    return f"{parts[0]}({', '.join(parts[1:])})" if len(parts) > 1 else a[1:-1]


def opts(a):
    """{k: v,k2: [x]} の形の引数を辞書にする（値の [ ] は外す）"""
    out = {}
    for item in split_args(a[1:-1]) if a.startswith("{") and a.endswith("}") else []:
        k, _, v = item.partition(":")
        v = v.strip()
        out[k.strip()] = v[1:-1] if v.startswith("[") and v.endswith("]") else v
    return out


def special(cmd, raw, args, W, lang):
    """引数が { } の中にあるコマンドの言い換え。読めないときは None"""
    o = opts(raw[0]) if raw else {}
    if cmd == "dateCalculation":
        what = DATE_WHAT.get((o.get("date_type"), o.get("date_format")))
        when = DATE_WHEN.get(o.get("duration_array", "").replace(" ", ""))
        if what and when and o.get("variable"):
            return W[cmd].format(var=o["variable"], what=what[lang], when=when[lang])
    elif cmd == "inputKeyBrowser":
        if o.get("second_key") or o.get("second_modifiers") or "first_key" not in o:
            return None  # 2つ目のキーがある形は、まだ確かめていない
        mods = [m.strip() for m in o.get("first_modifiers", "").split(",") if m.strip()]
        if o.get("use_command_key") == "true":
            mods = [KEY_OR_COMMAND[lang] if m == "Control" else m for m in mods]
        return W[cmd].format(keys=" + ".join(mods + [o["first_key"]]))
    elif cmd == "uploadFile":
        if o.get("source") == "asset" and o.get("file_name") and args:
            return W[cmd].format(args[0], file=o["file_name"])
    return None


def param_info(defs):
    """実行したときのテストケース（kind=steps）から、引数のある共有ステップのパラメータ名を拾う。
    戻り値: (手順番号 → {値: パラメータ名}, 共有ステップの手順番号 → [(パラメータ名, 値)])。
    公式 PDF は、共有ステップの行に「名前: 値」を1行ずつ出し、中の手順の値の前にも「名前: 」を付ける"""
    inner, shared = {}, {}
    by_name = {}  # (共有ステップの番号, パラメータ名) → 中の手順で使われた値（UI 要素は名前）
    for d in defs or []:
        names = d.get("step_param_names") or {}
        params = d.get("params") or {}
        parent = d["step_number"].rsplit(".", 1)[0] if "." in d["step_number"] else ""
        for key, name in names.items():
            v = params.get(key)
            if isinstance(v, dict):
                v = v.get("uiElementName")
            if isinstance(v, str) and v:
                inner.setdefault(d["step_number"], {})[v] = name
                by_name.setdefault((parent, name), v)
    for d in defs or []:
        args = (d.get("params") or {}).get("args")
        if d.get("command") != "shared_step" or not isinstance(args, dict):
            continue
        rows = []
        for name, v in args.items():
            v = v if isinstance(v, str) else by_name.get((d["step_number"], name))
            if v is None:  # 値が分からないパラメータがあるときは、その行には名前を出さない（推測しない）
                rows = []
                break
            rows.append((name, v))
        if rows:
            shared[d["step_number"]] = rows
    return inner, shared


def ja_fill(tpl, args):
    """日本語の文言に引数を入れる。公式 PDF（文字）と同じく、引数の前の空白は消し、
    引数の後ろの空白は、引数が英数字・記号（ASCII）で終わるときだけ残す
    （例「変数Today の値が${Last day} と一致する場合」「次へをクリック」）"""
    def put(m):
        a = args[int(m[1])]  # 引数が足りなければ IndexError（呼び出し側で表にないコマンドとして扱う）
        return "\x00" + a + ("\x01" if a and ord(a[-1]) < 128 else "\x02")
    s = re.sub(r"\{(\d+)\}", put, tpl)
    s = re.sub(r" ?\x00", "", s)
    s = re.sub(r"\x01", "", s)
    return re.sub(r"\x02 ?", "", s)


def parse_step(body, lang, pnames=None):
    """ログの1手順 → (文言, 種類)。種類: open / shared / comment / None。
    pnames: {値: パラメータ名}（共有ステップの中の手順）。その値の引数を「名前: 値」にする"""
    W = WORDS[lang]
    if body.startswith("sharedStep:"):
        return W["shared"].format(body.split(":", 1)[1].strip()), "shared"
    if body.startswith("otherwise "):  # 「または、〜の場合」（else if）。条件の部分を言い換えて前に付ける
        text, kind = parse_step(body[len("otherwise "):], lang, pnames)
        return W["otherwise"].format(text), kind
    m = re.match(r"(\w+)\((.*)\)$", body)
    if not m:
        UNKNOWN.append(body)
        return body, None
    cmd, argstr = m.groups()
    if cmd == "blankLine":
        return "", None
    if cmd == "comment":
        return "// " + split_args(argstr)[0], "comment"
    if cmd == "openBrowser":
        return W["openBrowser"].get(argstr, f"openBrowser({argstr})"), "open"
    if cmd == "webApi":
        url = re.search(r"url: ([^,]+)", argstr)
        method = re.search(r"method: (\w+)", argstr)
        if url and method:
            return W["webApi"].format(url=url.group(1), method=method.group(1).upper()), None
    raw = [a for a in split_args(argstr) if a.startswith("{") and a.endswith("}")]
    args = [unbr(a) for a in split_args(argstr) if not (a.startswith("{") and a.endswith("}"))]
    if pnames:
        args = [f"{pnames[a]}: {a}" if a in pnames else a for a in args]
    if cmd in ("dateCalculation", "inputKeyBrowser", "uploadFile"):
        t = special(cmd, raw, args, W, lang)
        if t is not None:
            return t, None
    elif cmd in W and isinstance(W[cmd], str):
        try:
            if cmd == "arithmeticOperation":  # (変数, 演算, 左, 右)。演算は分かるものだけ記号にする
                if len(args) < 4 or args[1] not in OPS:
                    raise IndexError
                return W[cmd].format(*args, op=OPS[args[1]]), None
            return (ja_fill(W[cmd], args) if lang == "ja" else W[cmd].format(*args)), None
        except IndexError:
            pass
    UNKNOWN.append(body)
    return readable(cmd, args, lang), None


def readable(cmd, args, lang="ja"):
    """表にないコマンドを、ログのままではなく読める形にする
    （例 fooBar([A], B, {…}) → 日本語「コマンド fooBar：A, B」、英語「foo bar: A, B」）。
    手順5で AI が step_text に正しい文言を入れれば、そちらが使われる"""
    vals = ", ".join(a for a in args if a)
    if lang == "ja":
        return f"コマンド {cmd}：{vals}" if vals else f"コマンド {cmd}"
    words = re.sub(r"(?<!^)(?=[A-Z])", " ", cmd).lower()
    return f"{words}: {vals}" if vals else words


def numkey(n):
    return tuple(int(x) for x in n.split("."))


def end_rows(defs, executed, lang):
    """実行したときのテストケース（kind=steps）から、ログに出ない終わりの行を拾う。
    対応する開始の行（if… / repeat…）が実行されたときだけ出す（実行しなかった分岐の中の終わりは出さない）"""
    out = []
    for i, d in enumerate(defs):
        cmd, num = d["command"], d["step_number"]
        if cmd == "otherwise":  # MCP は「その他の場合」を otherwise で返すことがある。else と同じに扱う
            cmd = "else"
        if d.get("disabled") or num in executed or cmd not in ("statement_end", "else"):
            continue
        parent = num.rsplit(".", 1)[0] if "." in num else ""
        depth, opener = 0, None
        for x in reversed(defs[:i]):  # 同じ階層をさかのぼって、対応する開始の行を探す
            xp = x["step_number"].rsplit(".", 1)[0] if "." in x["step_number"] else ""
            if xp != parent:
                continue
            if x["command"] == "statement_end":
                depth += 1
            elif x["command"].startswith(("if_", "repeat")) and not x.get("just_under_else_parts"):
                # just_under_else_parts の if は「または、〜の場合」（else if）。条件分岐の始まりではない
                if depth == 0:
                    opener = x
                    break
                depth -= 1
        if not opener or opener["step_number"] not in executed:
            continue
        if cmd == "else":  # 「その他の場合」は、その中の手順が実行されたときだけ出す（実行しなかった側は出さない）
            nxt = next((x["step_number"] for x in defs[i + 1:]
                        if x["command"] in ("statement_end", "else", "otherwise") and
                        (x["step_number"].rsplit(".", 1)[0] if "." in x["step_number"] else "") == parent), None)
            if not any(numkey(num) < numkey(e) and (nxt is None or numkey(e) < numkey(nxt)) for e in executed):
                continue
        kind = "else" if cmd == "else" else "repeat" if opener["command"].startswith("repeat") else "if"
        out.append((num, END_TEXT[lang][kind]))
    return out


def run_key(run):
    """テスト実行ごとの作業ファイルの名前。データパターン・同じテストケースの別の実行が上書きし合わないよう、
    テスト実行番号（とデータパターン番号）まで入れる"""
    key = f'{run["test_case_number"]}-{run["test_case_run_number"]}'
    if run.get("data_pattern_number"):
        key += f'-p{run["data_pattern_number"]}'
    return key


def parse_dt(v):
    """MagicPod の日時（ISO 形式）を読む。空なら None。
    Python 3.10 以前の fromisoformat は、末尾の Z と、3桁・6桁以外の小数の秒を読めないため、先に直す"""
    if not v:
        return None
    v = v.strip().replace("Z", "+00:00")
    v = re.sub(r"\.(\d+)", lambda m: "." + (m[1] + "000000")[:6], v, count=1)
    return datetime.fromisoformat(v)


def fmt(dt, lang):
    return dt.astimezone(JST).strftime(TIME[lang])


def make_case(run, data, log_lines, shots, meta, lang, defs=None):
    failed = {f["step_number"]: f["message"] for f in data.get("failed", [])}
    override = data.get("step_text", {})
    pinner, pshared = param_info(defs)
    steps = []
    for line in log_lines:
        m = STEP_LINE.search(line)
        if not m:
            continue  # 手順の行でないもの（条件の結果など）は、公式 PDF に無いので出さない
        num, body = m.groups()
        # 繰り返しの行はログで「[26] (2) repeat…(…)」と回数が付く → 公式 PDF と同じく「繰り返し 2」の印にする
        loop = re.match(r"^\((\d+)\)\s+", body.strip())
        body = body.strip()[loop.end():] if loop else body.strip()
        text, kind = parse_step(body, lang, pinner.get(num))
        if kind == "shared" and num in pshared:  # 引数のある共有ステップ：名前の下に「名前: 値」を1行ずつ
            text += "".join(f"\n{n}: {v}" for n, v in pshared[num])
        if num in override:
            text = override[num]
            if UNKNOWN and UNKNOWN[-1] == body:  # 言い換えを入れた手順は「表にないコマンド」に出さない
                UNKNOWN.pop()
        if loop:
            text = LOOP_TAG[lang].format(k=loop.group(1)) + "\n" + text
        elif body.startswith("if"):
            text = IF_TAG[lang] + "\n" + text
        # 繰り返しの中の手順も、公式 PDF と同じく番号はそのまま、毎回キャプチャを付ける
        # （キャプチャは手順番号ごとに1枚しか取れないので、どの回にも同じ画像が付く）
        img = shots.get(num)
        steps.append({
            "num": "" if kind == "open" else num, "text": text,
            "image": str(meta["dir"] / img) if img and img not in ("-", "ERR") else None,
            "comment": kind == "comment", "shared": kind == "shared",
            "failed": False, "error": "", "_num": num, "cmd": body.split("(")[0].strip(),
        })
    # ログに出ない終わりの行を、番号の位置に差し込む（その番号より小さい手順の最後の回のあと）
    executed = {st["_num"] for st in steps}
    for num, text in end_rows(defs or [], executed, lang):
        pos = max((i + 1 for i, st in enumerate(steps) if numkey(st["_num"]) < numkey(num)), default=0)
        img = shots.get(num)
        steps.insert(pos, {"num": num, "text": text,
                           "image": str(meta["dir"] / img) if img and img not in ("-", "ERR") else None,
                           "comment": False, "shared": False, "failed": False, "error": "", "_num": num, "cmd": "end"})
    # 共有ステップの行には、その中の最後の手順と同じ画像を付ける
    # （公式 PDF レポートと同じ）
    for i, st in enumerate(steps):
        if st["shared"] and not st["image"]:
            last = None
            for x in steps[i + 1:]:
                if not x["_num"].startswith(st["_num"] + "."):
                    break
                last = x
            if last and last["image"]:
                st["image"] = last["image"]
    # 失敗はその番号の最後の回に付ける（失敗するとテストはそこで止まるため）
    for st in reversed(steps):
        if st["_num"] in failed and not any(x["failed"] for x in steps if x["_num"] == st["_num"]):
            st["failed"], st["error"] = True, failed[st["_num"]]
    start, end = parse_dt(run.get("start_datetime")), parse_dt(run.get("end_datetime"))
    upd = parse_dt(data.get("updated_at"))
    dur = ""
    if start and end:
        sec = int((end - start).total_seconds())
        dur = f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"
    return {
        "order": run["batch_run_order"], "name": run["test_case_name"], "case_no": run["test_case_number"],
        "pattern": run.get("data_pattern_number"),
        "status": STATUS.get(run["status_name"], run["status_name"]),
        "start": fmt(start, lang) if start else "", "end": fmt(end, lang) if end else "", "duration": dur,
        "url": f'https://app.magicpod.com/{meta["org"]}/{meta["project"]}/batch-run/{meta["batch_run_number"]}/{run["batch_run_order"]}/',
        "summary": None if not SHOW_SUMMARY else (CURRENT_SUMMARY[lang] if upd and start and upd > start and data.get("summary_by") != "claude" else "")
        + (data.get("summary") or ""),
        "summary_label": CLAUDE_SUMMARY[lang] if data.get("summary_by") == "claude" else None,
        "warning": None if not SHOW_SUMMARY else NOTE[lang].format(u=fmt(upd, lang)) if upd and start and upd > start and data.get("summary_by") != "claude" else None,
        "steps": steps,
    }


def main(work, out, lang="ja"):
    work = Path(work)
    meta = json.loads((work / "runs.json").read_text(encoding="utf-8"))
    meta["dir"] = work
    shots = {}
    if (work / "shots.tsv").exists():
        for line in (work / "shots.tsv").read_text(encoding="utf-8").splitlines():
            p = [x.strip() for x in line.split("\t")]
            if len(p) == 3:
                shots.setdefault(p[0], {})[p[1]] = p[2]
    cases = []
    keys = [run_key(r) for r in meta["runs"]]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:  # 同じキーが2つある＝データパターンや実行パターンが混ざっている。上書きになるので止める
        sys.exit(f"runs.json に同じテスト実行が2回あります（{', '.join(sorted(dup))}）。"
                 "データ駆動のテストは data_pattern_number を付け、実行パターン（ブラウザ）ごとに作業フォルダを分けてください")
    skipped = []
    for run, key in zip(meta["runs"], keys):
        lp, cp = work / "logs" / f"{key}.log", work / "cases" / f"{key}.json"
        if not lp.exists():  # 中断・要確認のテスト実行は、実行ログが無いことがある。全体は止めずに、その分だけ飛ばす
            skipped.append(f'{run["batch_run_order"]}. {run["test_case_name"]}（{run.get("status_name", "")}）')
            continue
        data = json.loads(cp.read_text(encoding="utf-8")) if cp.exists() else {"failed": []}
        log_lines = lp.read_text(encoding="utf-8").splitlines()
        sp = work / "cases" / f"{key}.steps.json"  # 実行したときのテストケース（kind=steps）。無くてもよい
        defs = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else None
        cases.append(make_case(run, data, log_lines, shots.get(key, {}), meta, lang, defs))
    meta["created"] = datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    n, s = build(meta, cases, out, lang)
    print(f"{out}: {n} test cases, {s} steps")
    if skipped:
        print(f"注意：実行ログが無いため、次の {len(skipped)} 件は入れていません:")
        for x in skipped:
            print("  " + x)
    if UNKNOWN:
        print("表にないコマンド（読める形にして出しています。手順5で正しい文言にしてください）:")
        for u in dict.fromkeys(UNKNOWN):
            print("  " + u)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "ja")
