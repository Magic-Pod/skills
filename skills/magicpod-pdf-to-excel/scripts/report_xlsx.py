"""一括実行のテスト結果を Excel にする共通部分（PDF 版・MCP 版の両方で使う）。

build(meta, cases, out, lang) に渡す形:
  meta  = {"org", "project", "batch_run_number", "created", "browser"（実行パターンのブラウザ・端末。省略可）}
  cases = [{"order", "name", "case_no", "status", "start", "end", "duration", "url",
            "summary"（None なら要約の行を出さない）, "summary_label"（省略可）, "warning"（省略可）,
            "pattern"（データパターンの番号。省略可）, "browser"（ブラウザ・端末の名前。省略可）,
            "steps": [{"num", "text", "image"（bytes かファイルパス、無ければ None）,
                       "comment", "shared", "failed", "error"}]}]
  status は ok / failed / aborted / unresolved / running のどれか（unresolved は MagicPod の画面の「要確認」。画像差分などで人の確認を待っている結果）

このファイルは magicpod-batch-run-excel と magicpod-pdf-to-excel の両方の scripts/ に同じ中身で入っている。
直すときは両方を同じように直す（scripts/check-shared-scripts.sh が違いを見つける）。
"""
import io
import re
import sys

from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils.units import pixels_to_EMU
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from PIL import Image as PILImage

IMG_WIDTH_PX = 360  # Excel に貼る画像の幅（横長の画像）
IMG_PAD_PX = 4  # 画像をセルの上・左からこれだけ内側に置く（罫線に重ねない）
IMG_MAX_HEIGHT_PX = 530  # 画像の高さの上限。Excel の行の高さは最大 409pt（約545px）なので、縦長の画像はこの高さに収まるよう幅を縮める
IMG_SCALE = 1.5     # 保存する解像度（表示の何倍か）。小さいほどファイルが軽い（1.5 で文字が読める）
IMG_QUALITY = 75    # JPEG の画質

GREEN = "3DA85C"
RED = "DB3645"
ORANGE = "B35600"  # 要確認
HEAD_FILL = PatternFill("solid", fgColor="EEEEEE")
FAIL_FILL = PatternFill("solid", fgColor="FFEBED")
WARN_FILL = PatternFill("solid", fgColor="FFF4CC")
THIN = Side(style="thin", color="BBBBBB")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center")
LINK = Font(color="0563C1", underline="single")

LABELS = {
    "ja": {
        "title": "テスト結果レポート", "batch": "一括実行", "created": "レポート作成日時",
        "summary_line": "テストケース {n}件　成功 {ok}　失敗 {ng}　要確認 {rv}　その他 {other}",
        "list": "一覧", "cols": ["No", "テストケース名", "番号", "結果", "開始", "終了", "所要時間", "詳細", "MagicPod"],
        "to_sheet": "シートへ", "open": "結果を開く", "back": "← 一覧に戻る",
        "time": "実行時間", "duration": "所要時間", "summary": "AIによる要約", "pattern": "データパターン", "note": ("（", "・", "）"), "range": " 〜 ",
        "step_cols": ["番号", "画面キャプチャ", "手順", "エラー"], "shared": "共有ステップ", "blank": "（空行）",
        "status": {"ok": "成功", "failed": "失敗", "aborted": "中断", "unresolved": "要確認", "running": "実行中"},
    },
    "en": {
        "title": "Test Result Report", "batch": "Batch run", "created": "Report created",
        "summary_line": "Test cases {n}　Succeeded {ok}　Failed {ng}　Unresolved {rv}　Other {other}",
        "list": "Summary", "cols": ["No", "Test case", "Number", "Result", "Start", "End", "Duration", "Details", "MagicPod"],
        "to_sheet": "Open sheet", "open": "Open result", "back": "← Back to summary",
        "time": "Run time", "duration": "Duration", "summary": "AI summary", "pattern": "Data pattern", "note": (" (", ", ", ")"), "range": " - ",
        "step_cols": ["Step", "Screenshot", "Step", "Error"], "shared": "Shared step", "blank": "(blank line)",
        "status": {"ok": "Succeeded", "failed": "Failed", "aborted": "Aborted", "unresolved": "Unresolved", "running": "Running"},
    },
}


def case_label(case):
    """一覧の No とシート名の頭。データパターンがあれば「2-1」のように番号を付ける（同じテストケースのパターンを見分ける）"""
    return f'{case["order"]}-{case["pattern"]}' if case.get("pattern") else case["order"]


def case_note(case, L):
    """テストケース名の後ろに付ける（データパターン・ブラウザ）。どちらも無ければ空"""
    parts = []
    if case.get("pattern"):
        parts.append(f'{L["pattern"]} {case["pattern"]}')
    if case.get("browser"):
        parts.append(str(case["browser"]))
    left, sep, right = L["note"]
    return f"{left}{sep.join(parts)}{right}" if parts else ""


def sort_key(case):
    return (case["order"], int(case.get("pattern") or 0), str(case.get("browser") or ""))


def clean(v):
    """セルに入れる文字から、Excel が受け付けない制御文字を取り除く（文字列以外はそのまま）"""
    return ILLEGAL_CHARACTERS_RE.sub("", v) if isinstance(v, str) else v


def clean_case(case):
    """テストケース名・手順・エラー・要約などの文字を、まとめて clean() する（画像はそのまま）"""
    out = {k: clean(v) for k, v in case.items() if k != "steps"}
    out["steps"] = [{k: (v if k == "image" else clean(v)) for k, v in st.items()} for st in case.get("steps", [])]
    return out


def as_text(wb):
    """「=」で始まる値は、数式ではなく文字として入れる（入力値やログに「=」があっても計算されないように）"""
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f":
                    c.data_type = "s"


def safe_sheet_name(order, name, used):
    base = re.sub(r"[\[\]\*\?/\\:']", "_", f"{order}_{name}")[:31]
    s, i = base, 2
    while s in used:
        s = f"{base[:28]}_{i}"
        i += 1
    used.add(s)
    return s


def status_font(status):
    return Font(bold=True, color=GREEN if status == "ok" else RED if status == "failed" else ORANGE if status == "unresolved" else "666666")


def load_image(src):
    """bytes かファイルパスを、表示サイズの IMG_SCALE 倍の JPEG にする（拡大しても読める・ファイルは軽い）"""
    pil = PILImage.open(io.BytesIO(src) if isinstance(src, bytes) else src)
    w, h = IMG_WIDTH_PX, round(pil.height * IMG_WIDTH_PX / pil.width)
    if h > IMG_MAX_HEIGHT_PX:  # 縦長（スマホの画面など）は、行に収まるよう高さに合わせる
        w, h = round(pil.width * IMG_MAX_HEIGHT_PX / pil.height), IMG_MAX_HEIGHT_PX
    if pil.width > w * IMG_SCALE:  # 縦長でも、表示サイズの IMG_SCALE 倍まで縮める
        pil = pil.resize((round(w * IMG_SCALE), round(h * IMG_SCALE)), PILImage.LANCZOS)
    buf = io.BytesIO()
    pil.convert("RGB").save(buf, "JPEG", quality=IMG_QUALITY)
    buf.seek(0)
    xl = XLImage(buf)
    xl.width, xl.height = w, h
    return xl, h


def add_case_sheet(wb, sheet_name, case, L):
    ws = wb.create_sheet(sheet_name)
    ws.sheet_view.showGridLines = False
    for col, w in {"A": 14, "B": 52, "C": 48, "D": 48}.items():
        ws.column_dimensions[col].width = w

    ws["A1"] = f'{case["order"]}. {case["name"]}{case_note(case, L)}  #{case["case_no"]}'
    ws["A1"].font = Font(bold=True, size=14)
    ws["D1"] = L["status"].get(case["status"], case["status"])
    ws["D1"].font = status_font(case["status"])
    ws["D1"].alignment = Alignment(horizontal="right")
    r = 2
    if case.get("warning"):
        c = ws.cell(r, 1, "⚠ " + case["warning"])
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        c.fill, c.font, c.alignment = WARN_FILL, Font(bold=True, color="8A5A00"), WRAP
        ws.row_dimensions[r].height = 32
        r += 1
    info = [
        (L["time"], f'{case.get("start", "")}{L["range"]}{case.get("end", "")}'),
        (L["duration"], case.get("duration", "")),
        ("URL", case.get("url", "")),
    ]
    if case.get("summary") is not None:  # 要約を出さないとき（from_mcp.py の SHOW_SUMMARY）は行ごと出さない
        info.append((case.get("summary_label") or L["summary"], case["summary"]))
    has_summary = case.get("summary") is not None
    for i, (label, value) in enumerate(info):
        ws.cell(r, 1, label).font = Font(bold=True, color="666666")
        ws.cell(r, 1).alignment = Alignment(vertical="top", wrap_text=True)
        c = ws.cell(r, 2, value)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        c.alignment = WRAP
        if label == "URL" and value:
            c.hyperlink, c.font = value, LINK
        if has_summary and i == len(info) - 1:
            ws.row_dimensions[r].height = 15 * max(2, sum(len(v) // 70 + 1 for v in value.split("\n")))
        r += 1
    ws.cell(r, 1, L["back"]).hyperlink = f"#'{L['list']}'!A1"
    ws.cell(r, 1).font = LINK
    r += 2

    for col, label in enumerate(L["step_cols"], 1):
        c = ws.cell(r, col, label)
        c.font, c.fill, c.border, c.alignment = Font(bold=True), HEAD_FILL, BOX, CENTER
    ws.freeze_panes = ws.cell(r + 1, 1)
    r += 1

    for st in case["steps"]:
        ws.cell(r, 1, st["num"]).alignment = CENTER
        blank = not st["text"] and not st.get("shared")
        t = ws.cell(r, 3, L["blank"] if blank else st["text"])
        t.alignment = WRAP
        if st.get("comment") or blank:
            t.font = Font(color="666666", italic=True)
        if st.get("shared"):
            t.font = Font(bold=True)
        ws.cell(r, 4, st.get("error") or "").alignment = WRAP
        height = 20
        if st.get("image"):
            xl, h = load_image(st["image"])
            # セルの角ではなく、少し内側に置く（罫線に重ならない）。openpyxl の行・列は 0 始まり
            pad = pixels_to_EMU(IMG_PAD_PX)
            xl.anchor = OneCellAnchor(_from=AnchorMarker(col=1, colOff=pad, row=r - 1, rowOff=pad),
                                      ext=XDRPositiveSize2D(pixels_to_EMU(xl.width), pixels_to_EMU(xl.height)))
            ws.add_image(xl)
            height = (h + IMG_PAD_PX * 2) * 0.75 + 6  # 上下に余白
        if st.get("error"):
            height = max(height, 15 * sum(len(v) // 40 + 1 for v in st["error"].split("\n")) + 10)
        height = max(height, 15 * (len(st["text"]) // 34 + 1) + 6)
        ws.row_dimensions[r].height = min(height, 409)
        for col in range(1, 5):
            ws.cell(r, col).border = BOX
            if st.get("failed"):
                ws.cell(r, col).fill = FAIL_FILL
        if st.get("failed"):
            ws.cell(r, 1).font = Font(bold=True, color=RED)
        r += 1
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def check_text(meta, cases):
    """間違った結果を出さないための確かめ：文字化け（置き換え文字 U+FFFD）がある Excel は作らずに止める"""
    def bad(v):
        return isinstance(v, str) and "\ufffd" in v
    where = [k for k, v in meta.items() if bad(v)]
    for c in cases:
        if any(bad(v) for k, v in c.items() if k != "steps") or any(
                bad(v) for st in c.get("steps", []) for k, v in st.items() if k != "image"):
            where.append(f'{c.get("order", "")}. {c.get("name", "")}')
    if where:
        sys.exit("文字化けがあります（" + "、".join(map(str, where[:3])) + "）。この Excel は作らずに止めます。"
                 "作業ファイルが UTF-8 で書かれているか確かめてください")


def build(meta, cases, out, lang="ja"):
    check_text(meta, cases)
    L = LABELS[lang]
    cases = sorted((clean_case(c) for c in cases), key=sort_key)
    meta = {k: clean(v) for k, v in meta.items()}
    wb = Workbook()
    ws = wb.active
    ws.title = L["list"]
    ws.sheet_view.showGridLines = False
    ws["A1"] = L["title"]
    ws["A1"].font = Font(bold=True, size=16)
    ws["A2"] = f'{meta.get("org", "")} / {meta.get("project", "")}' + (f' / {meta["browser"]}' if meta.get("browser") else "")
    ws["A3"] = f'{L["batch"]} #{meta.get("batch_run_number", "")}　　{L["created"]}: {meta.get("created", "")}'
    ok = sum(c["status"] == "ok" for c in cases)
    ng = sum(c["status"] == "failed" for c in cases)
    rv = sum(c["status"] == "unresolved" for c in cases)
    ws["A4"] = L["summary_line"].format(n=len(cases), ok=ok, ng=ng, rv=rv, other=len(cases) - ok - ng - rv)
    ws["A4"].font = Font(bold=True)

    cols = L["cols"]
    for i, w in enumerate([6, 48, 8, 10, 24, 24, 10, 12, 14], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    hr = 6
    for i, label in enumerate(cols, 1):
        c = ws.cell(hr, i, label)
        c.font, c.fill, c.border, c.alignment = Font(bold=True), HEAD_FILL, BOX, CENTER
    ws.freeze_panes = ws.cell(hr + 1, 1)

    used = {L["list"]}
    for i, case in enumerate(cases, hr + 1):
        name = safe_sheet_name(case_label(case), case["name"], used)
        add_case_sheet(wb, name, case, L)
        values = [case_label(case), case["name"] + case_note(case, L), case["case_no"], L["status"].get(case["status"], case["status"]),
                  case.get("start", ""), case.get("end", ""), case.get("duration", ""), L["to_sheet"], L["open"]]
        for j, v in enumerate(values, 1):
            ws.cell(i, j, v).border = BOX
        ws.cell(i, 4).font = status_font(case["status"])
        ws.cell(i, 4).alignment = CENTER
        ws.cell(i, 8).hyperlink = f"#'{name}'!A1"
        ws.cell(i, 8).font = LINK
        if case.get("url"):
            ws.cell(i, 9).hyperlink = case["url"]
            ws.cell(i, 9).font = LINK
    ws.auto_filter.ref = f"A{hr}:{get_column_letter(len(cols))}{hr + len(cases)}"
    as_text(wb)
    wb.save(out)
    return len(cases), sum(len(c["steps"]) for c in cases)
