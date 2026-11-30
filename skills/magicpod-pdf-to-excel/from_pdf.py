"""MagicPod の一括実行テストレポート（PDF）を 1つの Excel にまとめる。

使い方: python from_pdf.py <PDF の zip またはフォルダ> <出力 .xlsx>
日本語・英語のテストレポートに対応（言語は PDF から自動で判定する）
"""
import io
import re
import sys
import zipfile
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report_xlsx import build  # noqa: E402

# PDF のレイアウト（A4・pt）。番号セルは x=66〜107 の灰色の枠
NUM_X0, NUM_X1 = 60, 110
# 番号セルの色。テストレポートの版で少し違う（2026-11 時点の版は青みのある灰色）
NUMBER_CELL_FILLS = ((0.93, 0.93, 0.93), (0.941, 0.949, 0.957))
PINK = (1.0, 0.92, 0.93)
SUMMARY_WRAP_X = 500  # AI 要約の行がここより右まで届いていたら折り返し
# 「要確認」は API の unresolved（画像差分などで人の確認を待っている結果）。古い版のスキルが使っていた「未解決」も読めるようにしておく
STATUS_JA = {"成功": "ok", "失敗": "failed", "中断": "aborted", "要確認": "unresolved", "未解決": "unresolved", "実行中": "running"}
STATUS_EN = {"Succeeded": "ok", "Failed": "failed", "Aborted": "aborted", "Unresolved": "unresolved", "Running": "running"}
STATUS = {**STATUS_JA, **STATUS_EN}
STATUS_CHARS = set("".join(STATUS_JA))
FAILED_WORDS = ("失敗", "Failed")
SHARED_PREFIXES = (("共有ステップ", "[共有ステップ]"), ("Shared step", "[Shared step]"))
# 見出しの項目名（日本語・英語）
CREATED = ("作成日時", "Created at")
EXEC_TIME = ("実行時間", "Execution time")
DATA_PATTERN = ("データパターン", "Data pattern")
DURATION = ("所要時間", "Duration")
SUMMARY = ("AIによる要約", "AI summary")


def is_status_part(line):
    """結果の欄（成功・失敗など）か。名前の右に置かれ、場所は名前の長さで変わる。
    日本語は縦に1文字ずつ分かれることもある。英語は1語のまま（Succeeded など）"""
    t = line[3].strip()
    if line[1] <= 200 or not t:
        return False
    return t in STATUS_EN or (len(t) <= 3 and set(t) <= STATUS_CHARS)


def label_value(t, labels):
    """「作成日時: …」のような行なら、値を返す（そうでなければ None）"""
    for lb in labels:
        if t.startswith(lb):
            rest = t[len(lb):].lstrip()
            if rest.startswith(":") or rest.startswith("："):
                return rest[1:].strip()
    return None


def split_period(v):
    """実行時間の「開始 〜 終了」（英語は「開始 - 終了」）を分ける。終了が無いときは空にする"""
    for sep in ("〜", "～", "~", " - "):
        if sep in v:
            a, b = v.split(sep, 1)
            return a.strip(), b.strip()
    return v.strip(), ""

def near(c, target, tol=0.02):
    return c is not None and all(abs(a - b) <= tol for a, b in zip(c, target))


def page_lines(page):
    """1行ずつ (y0, x0, x1, text, color)。span の間が空いていればスペースを入れる"""
    out = []
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            text, prev_x1 = "", None
            for s in l["spans"]:
                if prev_x1 is not None and s["bbox"][0] - prev_x1 > 1.5:
                    text += " "
                text += s["text"]
                prev_x1 = s["bbox"][2]
            if text.strip():
                out.append((l["bbox"][1], l["bbox"][0], l["bbox"][2], text.strip(), l["spans"][0]["color"]))
    return sorted(out)


def join_wrapped(lines, wrap_x):
    """PDF の折り返し（右端まで届いた行）はつなげ、それ以外の改行は残す"""
    out = ""
    for i, (t, x1) in enumerate(lines):
        out += t
        if i < len(lines) - 1 and x1 < wrap_x:
            out += "\n"
    return out


def parse_pdf(path, label=""):
    # zip の中の PDF はメモリ上のデータ（BytesIO）で来る。PyMuPDF ではデータは stream= で渡す
    if isinstance(path, io.BytesIO):
        doc = pymupdf.open(stream=path.getvalue(), filetype="pdf")
    else:
        doc = pymupdf.open(path)
    head = {"summary": [], "lang": "ja"}
    steps = []
    hdr_all, header_done = [], False
    for pno, page in enumerate(doc):
        lines = page_lines(page)
        rects = [d["rect"] for d in page.get_drawings()
                 if d.get("fill") and any(near(d["fill"], c) for c in NUMBER_CELL_FILLS)]
        rows = sorted({(round(r.y0), round(r.y1)) for r in rects
                       if abs(r.x0 - 66) < 3 and abs(r.x1 - 107) < 3})
        pinks = [d["rect"] for d in page.get_drawings() if d.get("fill") and near(d["fill"], PINK)]
        images = page.get_image_info(xrefs=True)

        # 最初の手順の行より上が見出し。AI 要約・エラー・URL が長いと2ページ目以降に続くので、手順の行が出てくるまで読む
        # （ページ番号ぶん y をずらして、ページをまたいでも上から順に並ぶようにする）
        if not header_done:
            top = rows[0][0] if rows else page.rect.height
            hdr_all += [(pno * 10000 + l[0],) + tuple(l[1:]) for l in lines if l[0] < top]
            header_done = bool(rows) or pno == len(doc) - 1
        if header_done and hdr_all is not None:
            hdr, hdr_all = hdr_all, None
            in_summary = False
            # テストケース名の行：長い名前は折り返され（例：「5. …続け」「#120」「る）」）、
            # 右端の結果も縦に分かれる（「失」「敗」）。名前〜「実行時間」（データ駆動のテストは「データパターン」）の手前までをまとめて読む
            ti = next((i for i, l in enumerate(hdr) if re.match(r"^\d+\.\s", l[3])), None)
            skip = set()
            if ti is not None:
                ei = next((i for i in range(ti + 1, len(hdr))
                           if hdr[i][3].startswith(EXEC_TIME + DATA_PATTERN)), len(hdr))
                block = hdr[ti:ei]
                skip = {(l[0], l[1], l[3]) for l in block}
                nums = [l[3] for l in block if not is_status_part(l) and re.fullmatch(r"#\d+", l[3].strip())]
                name = "".join(l[3] for l in block if not is_status_part(l) and not re.fullmatch(r"#\d+", l[3].strip()))
                if nums:
                    name = f"{name} {nums[0].strip()}"
                m = re.match(r"^(\d+)\.\s*(.*?)\s*#(\d+)$", name.strip())
                if m:
                    head["order"], head["name"], head["case_no"] = int(m[1]), m[2], int(m[3])
                status = "".join(l[3].strip() for l in block if is_status_part(l))
                if status in STATUS:
                    head["status"] = status
            for y, x0, x1, t, _ in hdr:
                if (y, x0, t) in skip:
                    continue
                if in_summary:  # AI 要約の中の行は、「URL」などで始まっていても要約の文として読む
                    head["summary"].append((t, x1))
                elif label_value(t, CREATED) is not None:
                    head["created"] = label_value(t, CREATED)
                    if t.startswith(CREATED[1]):
                        head["lang"] = "en"
                elif " / " in t and "project" not in head:
                    head["org"], head["project"] = [s.strip() for s in t.split(" / ", 1)]
                elif re.match(r"^\d+\.\s", t) and "name" not in head:
                    m = re.match(r"^(\d+)\.\s*(.*?)\s*#(\d+)$", t)
                    if m:
                        head["order"], head["name"], head["case_no"] = int(m[1]), m[2], int(m[3])
                elif t in STATUS:
                    head["status"] = t
                elif label_value(t, DATA_PATTERN) is not None:
                    head["pattern"] = label_value(t, DATA_PATTERN)
                elif label_value(t, EXEC_TIME) is not None:
                    head["start"], head["end"] = split_period(label_value(t, EXEC_TIME))
                elif label_value(t, DURATION) is not None:
                    head["duration"] = label_value(t, DURATION)
                elif label_value(t, ("URL",)) is not None:
                    head["url"] = label_value(t, ("URL",))
                elif t in SUMMARY:
                    in_summary = True

        for y0, y1 in rows:
            num = " ".join(t for y, x0, x1, t, _ in lines if y0 <= y < y1 and x1 <= NUM_X1)
            img = next((i for i in images if y0 <= (i["bbox"][1] + i["bbox"][3]) / 2 < y1
                        and i["bbox"][0] > NUM_X1), None)
            pink = next((p for p in pinks if y0 <= p.y0 < y1), None)
            text, error = [], []
            comment = shared = failed = False
            for y, x0, x1, t, color in lines:
                if not (y0 <= y < y1) or x0 < NUM_X1:
                    continue
                if pink and pink.y0 <= y < pink.y1:
                    if t in FAILED_WORDS:
                        failed = True
                    elif x0 > 160:
                        error.append((t, x1))
                    continue
                for word, mark in SHARED_PREFIXES:
                    if t.startswith(word):
                        shared = True
                        t = t.replace(word, mark, 1)
                        break
                if t.startswith("//"):
                    comment = True
                text.append(t)
            steps.append({
                "num": num,
                "text": " ".join(text),
                "image": doc.extract_image(img["xref"]) if img else None,
                "comment": comment, "shared": shared,
                "failed": failed or bool(pink), "error": join_wrapped(error, pink.x1 - 25 if pink else 0),
            })
    head["summary"] = join_wrapped(head["summary"], SUMMARY_WRAP_X)
    if "order" not in head:
        raise ValueError(f"{label}: テストケースの番号と名前を読めませんでした（テストレポートの見た目が変わった可能性があります）")
    # テストレポートでない PDF か、見た目が変わった。0手順のまま出すと間違った結果になるので止める
    # （罫線だけを拾った、番号も文言もない行は手順に数えない）
    if not any(st["num"] or st["text"] for st in steps):
        raise ValueError(f"{label}: 手順が1つも見つかりませんでした（MagicPod のテストレポートでない PDF か、"
                         "テストレポートの見た目が変わった可能性があります）")
    return head, steps


# テストレポートの PDF の名前（例 001_….pdf、データ駆動は 002_001_….pdf）。
# これに当てはまらない PDF（このスキルが作った一覧付きの PDF など）は読まない
REPORT_NAME = re.compile(r"^\d{3}(_\d{3})?_.+\.pdf$", re.IGNORECASE)


def collect_pdfs(src):
    """zip かフォルダから、テストレポートの PDF を集める。フォルダは中のフォルダも探す"""
    src = Path(src)
    if src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src) as z:
            return [(Path(n).name, io.BytesIO(z.read(n))) for n in sorted(z.namelist())
                    if REPORT_NAME.match(Path(n).name) and not n.startswith("__MACOSX")]
    return [(p.name, p) for p in sorted(src.rglob("*.pdf"), key=lambda p: (p.name, str(p)))
            if REPORT_NAME.match(p.name) and "__MACOSX" not in p.parts]


def main(src, out):
    pdfs = collect_pdfs(src)
    if not pdfs:
        sys.exit("テストレポートの PDF（001_….pdf の形の名前）が見つかりません")
    names = [n for n, _ in pdfs]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:  # 中のフォルダに同じテストレポートが2つある（別の一括実行・別の言語など）。混ぜないように止める
        sys.exit(f"同じ名前のテストレポートが2つあります（{', '.join(dup[:3])}）。一括実行・言語ごとに、別のフォルダか zip にしてください")
    cases = []
    for label, f in pdfs:
        try:
            head, steps = parse_pdf(f, label)
        except ValueError as e:
            sys.exit(f"読めない PDF がありました: {e}")
        except Exception as e:  # テストレポートでない PDF・壊れた PDF など。どのファイルかを出して止める
            sys.exit(f"読めない PDF がありました: {label}（{type(e).__name__}: {e}）。MagicPod のテストレポートの PDF か確かめてください")
        for st in steps:
            if st["image"]:
                st["image"] = st["image"]["image"]
        head["status"] = STATUS.get(head.get("status"), head.get("status", ""))
        head["steps"] = steps
        cases.append(head)
    h0 = min(cases, key=lambda c: c["order"])
    batch_no = re.search(r"/batch-run/(\d+)/", h0.get("url", ""))
    meta = {"org": h0.get("org", ""), "project": h0.get("project", ""),
            "batch_run_number": batch_no[1] if batch_no else "", "created": h0.get("created", "")}
    langs = {c["lang"] for c in cases}
    if len(langs) > 1:
        sys.exit("日本語と英語のテストレポートが混ざっています。言語ごとに分けてください")
    n, s = build(meta, cases, out, langs.pop())
    print(f"{out}: {n} test cases, {s} steps")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
