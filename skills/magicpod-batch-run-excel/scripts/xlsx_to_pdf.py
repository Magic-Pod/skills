"""Excel（magicpod-batch-run-excel の出力）を PDF にする。
xlsx -> HTML（シートごとに改ページ。セルの値・色・太字・結合・画像・リンクを再現）-> ヘッドレスの Chrome か Edge で PDF。
- ブラウザは Mac・Windows・Linux の決まった場所と PATH から探す（環境変数 CHROME で場所を指定することもできる）
- 見つからないときは、PDF の代わりに HTML（<出力名>.html。画像も中に入っている）を残す。ブラウザで開いて印刷すれば PDF になる
- 「シートへ」「一覧に戻る」は PDF の中のリンクになる
- 失敗した手順のエラーは、PDF では最初の1行だけ（全文は Excel に残る）
- 手順の表の最後に続く空行は、PDF では出さない（空行だけのページを作らないため）
使い方: ~/.magicpod-excel/bin/python -I xlsx_to_pdf.py <in.xlsx> <out.pdf>

このファイルは magicpod-batch-run-excel と magicpod-pdf-to-excel の両方の scripts/ に同じ中身で入っている。
直すときは両方を同じように直す（scripts/check-shared-scripts.sh が違いを見つける）。
"""
import base64, html, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter



def find_browser():
    """PDF にするブラウザ（Chrome か Edge）を探す。見つからなければ None"""
    if os.environ.get("CHROME") and os.path.exists(os.environ["CHROME"]):
        return os.environ["CHROME"]
    cands = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",  # Mac
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
    ]
    for env in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):  # Windows
        base = os.environ.get(env)
        if base:
            cands += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                      os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    for c in cands:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "microsoft-edge", "microsoft-edge-stable", "chrome", "msedge"):  # Linux など（PATH）
        found = shutil.which(name)
        if found:
            return found
    return None

FAIL_FILL = "FFEBED"
BLANK = ("（空行）", "(blank line)")
MORE = {"ja": "（全文は Excel にあります）", "en": "(full text in the Excel file)"}


def color(c):
    try:
        if c and c.fill_type == "solid" and c.fgColor.type == "rgb":
            v = c.fgColor.rgb[-6:]
            if v != "000000":
                return v
    except Exception:
        pass
    return None


def font_color(f):
    try:
        if f.color is not None and f.color.type == "rgb":
            return "#" + f.color.rgb[-6:]
    except Exception:
        pass
    return None


def link_of(cell, anchors):
    """セルのリンク先。ブック内（#'シート'!A1）は PDF 内のアンカーに変える"""
    h = cell.hyperlink
    if not h:
        return None
    loc = h.location or (h.target[1:] if h.target and h.target.startswith("#") else None)
    if loc:
        name = re.sub(r"^'?(.*?)'?!.*$", r"\1", loc)
        return "#" + anchors[name] if name in anchors else None
    return h.target


def sheet_html(ws, sid, anchors, lang):
    imgs = {}
    for im in ws._images:
        a = im.anchor._from
        fmt = (im.format or "png").lower()
        imgs.setdefault((a.row + 1, a.col + 1), []).append(
            f'<img src="data:image/{fmt};base64,{base64.b64encode(im._data()).decode()}">')
    merged, skip = {}, set()
    for mr in ws.merged_cells.ranges:
        merged[(mr.min_row, mr.min_col)] = (mr.max_row - mr.min_row + 1, mr.max_col - mr.min_col + 1)
        for r in range(mr.min_row, mr.max_row + 1):
            for c in range(mr.min_col, mr.max_col + 1):
                if (r, c) != (mr.min_row, mr.min_col):
                    skip.add((r, c))
    ncol = ws.max_column
    table_start = next((r for r in range(1, ws.max_row + 1)
                        if all(ws.cell(r, k).value is not None for k in range(1, ncol + 1))), 1)
    # 表の最後に続く空行（画像なし）は出さない
    last = ws.max_row
    while last > table_start and ws.cell(last, 3).value in BLANK and not imgs.get((last, 2)):
        last -= 1
    widths = [(ws.column_dimensions[get_column_letter(i)].width or 10) for i in range(1, ncol + 1)]
    total = sum(widths)
    out = [f'<section id="{sid}"><h1>{html.escape(ws.title)}</h1><table><colgroup>']
    out += [f'<col style="width:{w / total * 100:.1f}%">' for w in widths]
    out.append('</colgroup>')
    for r in range(1, last + 1):
        out.append('<tr>')
        for c in range(1, ncol + 1):
            if (r, c) in skip:
                continue
            cell = ws.cell(r, c)
            st = []
            bg = color(cell.fill)
            if bg:
                st.append(f"background:#{bg}")
            if cell.font and cell.font.bold:
                st.append("font-weight:bold")
            if cell.font and cell.font.italic:
                st.append("font-style:italic")
            fc = font_color(cell.font)
            if fc and fc != "#000000":
                st.append(f"color:{fc}")
            span = ""
            if (r, c) in merged:
                rs, cs = merged[(r, c)]
                span = f' rowspan="{rs}" colspan="{cs}"'
            elif r < table_start and (r, c) not in imgs:
                cs = 1
                while c + cs <= ncol and ws.cell(r, c + cs).value is None and (r, c + cs) not in merged:
                    skip.add((r, c + cs))
                    cs += 1
                if cs > 1:
                    span = f' colspan="{cs}"'
            v = "" if cell.value is None else str(cell.value)
            if r > table_start and c == 4 and bg == FAIL_FILL and "\n" in v.strip():
                txt = html.escape(v.strip().split("\n")[0]) + f'<br><span class="more">{MORE[lang]}</span>'
            else:
                txt = html.escape(v).replace("\n", "<br>")
            href = link_of(cell, anchors)
            if href:
                txt = f'<a href="{html.escape(href)}">{txt}</a>'
            txt += "".join(imgs.get((r, c), []))
            out.append(f'<td{span} style="{";".join(st)}">{txt}</td>')
        out.append('</tr>')
    out.append('</table></section>')
    return "".join(out)


CSS = """
@page { size: A4 landscape; margin: 10mm; }
body { font-family: 'Hiragino Sans', 'Noto Sans JP', sans-serif; font-size: 9pt; }
section { page-break-after: always; }
section:last-child { page-break-after: auto; }
h1 { font-size: 12pt; margin: 0 0 6px; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
td { border: 1px solid #bbb; padding: 3px 5px; vertical-align: top; word-break: break-word; }
tr { page-break-inside: avoid; }
img { display: block; max-width: 100%; max-height: 62mm; margin-top: 2px; }
a { color: #1a5fb4; }
.more { color: #666; font-size: 8pt; }
"""


def main(src, dst):
    wb = load_workbook(src)
    lang = "en" if wb.worksheets[0]["A1"].value == "Test Result Report" else "ja"
    anchors = {ws.title: f"s{i}" for i, ws in enumerate(wb.worksheets)}
    body = "".join(sheet_html(ws, anchors[ws.title], anchors, lang) for ws in wb.worksheets)
    title = html.escape(os.path.splitext(os.path.basename(dst))[0])
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
           f'<style>{CSS}</style></head><body>{body}</body></html>')
    def keep_html(reason):
        """PDF にできないときは、HTML を残して終わる（ブラウザで開いて印刷すれば PDF になる）"""
        keep = os.path.splitext(dst)[0] + ".html"
        open(keep, "w", encoding="utf-8").write(doc)
        print(f"{reason}。{keep} をブラウザで開いて印刷すると PDF になります")
        sys.exit(2)

    browser = find_browser()
    if not browser:
        keep_html("Chrome・Edge が見つかりませんでした")
    if os.path.exists(dst):  # 前の PDF が残っていると、作れなかったのに作れたように見えるので消す
        os.remove(dst)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "report.html")
        open(p, "w", encoding="utf-8").write(doc)
        try:
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                            f"--print-to-pdf={os.path.abspath(dst)}", Path(p).resolve().as_uri()],
                           check=True, capture_output=True, timeout=180)
        except subprocess.TimeoutExpired:
            keep_html("ブラウザが3分以内に PDF を作り終えませんでした")
        except subprocess.CalledProcessError as e:
            # AI ツールのサンドボックスの中では、画面なしのブラウザが途中で落ちることがある（終了コードが負＝シグナル）
            err = (e.stderr or b"").decode("utf-8", "replace").strip().splitlines()[-3:]
            hint = "（AI ツールのサンドボックスの中では落ちることがあります。追加の権限で実行し直してください）" if e.returncode < 0 else ""
            keep_html(f"ブラウザが PDF を作れませんでした（終了コード {e.returncode}）{hint} {' / '.join(err)}".strip())
    if not os.path.exists(dst) or os.path.getsize(dst) == 0:  # ブラウザが正常に終わっても、PDF を書かないことがある
        keep_html("ブラウザは終わりましたが、PDF ができていませんでした")
    print("ok", dst, len(wb.worksheets), "sheets")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
