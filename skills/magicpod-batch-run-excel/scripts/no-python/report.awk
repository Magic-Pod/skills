# report.tsv（Claude が書く）から、Excel（.xlsx の中身の XML）と PDF 用の HTML を作る。
# Python を使わない版。build_report.sh から呼ぶ（直接は使わない）。
# macOS の awk・gawk・mawk のどれでも動くように、標準の機能だけを使う。
#
# 受け取る変数: T（作業フォルダ）, IMGS（画像の一覧: パス<TAB>media名<TAB>幅<TAB>高さ）, FULLERR（1=PDF にエラーの全文を出す）
BEGIN {
    FS = "\t"
    while ((getline line < IMGS) > 0) {
        split(line, p, "\t")
        media[p[1]] = p[2]; imw[p[2]] = p[3] + 0; imh[p[2]] = p[4] + 0
    }
    close(IMGS)
    nc = 0
}
$1 == "meta"    { meta[$2] = $3; next }
$1 == "case"    { nc++; C_order[nc] = $2; C_no[nc] = $3; C_sheet[nc] = $4; C_name[nc] = $5; C_status[nc] = $6
                  C_start[nc] = $7; C_end[nc] = $8; C_dur[nc] = $9; C_url[nc] = $10; ns[nc] = 0; next }
$1 == "summary" { C_sumlabel[nc] = $2; C_sum[nc] = unesc($3); next }
$1 == "warning" { C_warn[nc] = unesc($2); next }
$1 == "step"    { k = ++ns[nc]; S_num[nc, k] = $2; S_flags[nc, k] = $3; S_img[nc, k] = $4
                  S_text[nc, k] = unesc($5); S_err[nc, k] = unesc($6); next }

function unesc(s) { gsub(/\\n/, "\n", s); gsub(/\\t/, " ", s); return s }
function xesc(s) {
    gsub(/[\001-\010\013\014\016-\037]/, "", s)  # Excel が受け付けない制御文字を除く
    gsub(/&/, "\\&amp;", s); gsub(/</, "\\&lt;", s); gsub(/>/, "\\&gt;", s); gsub(/"/, "\\&quot;", s)
    return s
}
function hesc(s) { s = xesc(s); gsub(/\n/, "<br>", s); return s }
# 文字数（UTF-8。awk がバイトで数える環境でも、日本語1文字を1と数える）
function clen(s,    t, a) { t = s; a = gsub(/[\001-\177]/, "", t); return a + int(length(t) / 3 + 0.5) }
function nlines(s, w,    n, i, arr, tot) { n = split(s, arr, "\n"); tot = 0; for (i = 1; i <= n; i++) tot += int(clen(arr[i]) / w) + 1; return tot }
function firstline(s,    arr) { split(s, arr, "\n"); return arr[1] }
function has(f, c) { return index(f, c) > 0 }
function cs(ref, st, v) {
    if (v == "") return "<c r=\"" ref "\" s=\"" st "\"/>"
    return "<c r=\"" ref "\" s=\"" st "\" t=\"inlineStr\"><is><t xml:space=\"preserve\">" xesc(v) "</t></is></c>"
}
function cn(ref, st, v) { return "<c r=\"" ref "\" s=\"" st "\"><v>" v "</v></c>" }
# 数字なら数値のセル、そうでなければ文字のセル（データ駆動の順番「2-1」は文字にする）
function cnum(ref, st, v) { return (v ~ /^[0-9]+$/) ? cn(ref, st, v) : cs(ref, st, v) }
function row(r, cells, ht) {
    if (ht != "") return "<row r=\"" r "\" ht=\"" ht "\" customHeight=\"1\">" cells "</row>"
    return "<row r=\"" r "\">" cells "</row>"
}
function qsheet(n) { gsub(/'/, "''", n); return "'" n "'" }
function stfont(s) { return s == "ok" ? 5 : (s == "failed" ? 6 : 7) }
function stright(s) { return s == "ok" ? 10 : (s == "failed" ? 11 : 12) }
function out(f, s) { printf "%s", s > f }

function labels(lang) {
    if (lang == "en") {
        L["title"] = "Test Result Report"; L["batch"] = "Batch run"; L["created"] = "Report created"
        L["line"] = "Test cases %d　Succeeded %d　Failed %d　Unresolved %d　Other %d"; L["list"] = "Summary"
        split("No|Test case|Number|Result|Start|End|Duration|Details|MagicPod", COLS, "|")
        L["to_sheet"] = "Open sheet"; L["open"] = "Open result"; L["back"] = "← Back to summary"
        L["time"] = "Run time"; L["duration"] = "Duration"; L["summary"] = "AI summary"
        split("Step|Screenshot|Step|Error", SCOLS, "|"); L["blank"] = "(blank line)"
        ST["ok"] = "Succeeded"; ST["failed"] = "Failed"; ST["aborted"] = "Aborted"; ST["unresolved"] = "Unresolved"; ST["running"] = "Running"
        L["more"] = "(full text in the Excel file)"
    } else {
        L["title"] = "テスト結果レポート"; L["batch"] = "一括実行"; L["created"] = "レポート作成日時"
        L["line"] = "テストケース %d件　成功 %d　失敗 %d　要確認 %d　その他 %d"; L["list"] = "一覧"
        split("No|テストケース名|番号|結果|開始|終了|所要時間|詳細|MagicPod", COLS, "|")
        L["to_sheet"] = "シートへ"; L["open"] = "結果を開く"; L["back"] = "← 一覧に戻る"
        L["time"] = "実行時間"; L["duration"] = "所要時間"; L["summary"] = "AIによる要約"
        split("番号|画面キャプチャ|手順|エラー", SCOLS, "|"); L["blank"] = "（空行）"
        ST["ok"] = "成功"; ST["failed"] = "失敗"; ST["aborted"] = "中断"; ST["unresolved"] = "要確認"; ST["running"] = "実行中"
        L["more"] = "（全文は Excel にあります）"
    }
}
function stname(s) { return (s in ST) ? ST[s] : s }

END {
    labels(meta["lang"])
    split("A B C D E F G H I", COL, " ")
    NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    NS_PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
    REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    ok = 0; ng = 0; rv = 0
    for (i = 1; i <= nc; i++) { if (C_status[i] == "ok") ok++; else if (C_status[i] == "failed") ng++; else if (C_status[i] == "unresolved") rv++ }
    summary_line = sprintf(L["line"], nc, ok, ng, rv, nc - ok - ng - rv)
    head = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>\n"

    # ---------- 一覧シート ----------
    f = T "/xl/worksheets/sheet1.xml"; rf = T "/xl/worksheets/_rels/sheet1.xml.rels"
    hr = 6; last = hr + nc
    out(f, head "<worksheet xmlns=\"" NS_MAIN "\" xmlns:r=\"" NS_R "\">")
    out(f, "<sheetViews><sheetView showGridLines=\"0\" workbookViewId=\"0\"><pane ySplit=\"" hr "\" topLeftCell=\"A" hr + 1 "\" activePane=\"bottomLeft\" state=\"frozen\"/></sheetView></sheetViews>")
    out(f, "<sheetFormatPr defaultRowHeight=\"15\"/><cols>")
    split("6 48 8 10 24 24 10 12 14", W, " ")
    for (j = 1; j <= 9; j++) out(f, "<col min=\"" j "\" max=\"" j "\" width=\"" W[j] "\" customWidth=\"1\"/>")
    out(f, "</cols><sheetData>")
    out(f, row(1, cs("A1", 2, L["title"])))
    out(f, row(2, cs("A2", 0, meta["org"] " / " meta["project"] (meta["browser"] != "" ? " / " meta["browser"] : ""))))
    out(f, row(3, cs("A3", 0, L["batch"] " #" meta["batch"] "　　" L["created"] ": " meta["created"])))
    out(f, row(4, cs("A4", 1, summary_line)))
    cells = ""; for (j = 1; j <= 9; j++) cells = cells cs(COL[j] hr, 3, COLS[j]); out(f, row(hr, cells))
    links = ""; rels = ""; nrel = 0
    for (i = 1; i <= nc; i++) {
        r = hr + i
        cells = cnum("A" r, 4, C_order[i]) cs("B" r, 4, C_name[i]) cn("C" r, 4, C_no[i]) cs("D" r, stfont(C_status[i]), stname(C_status[i])) \
                cs("E" r, 4, C_start[i]) cs("F" r, 4, C_end[i]) cs("G" r, 4, C_dur[i]) cs("H" r, 8, L["to_sheet"]) cs("I" r, 8, L["open"])
        out(f, row(r, cells))
        links = links "<hyperlink ref=\"H" r "\" location=\"" xesc(qsheet(C_sheet[i]) "!A1") "\" display=\"" xesc(L["to_sheet"]) "\"/>"
        if (C_url[i] != "") {
            nrel++; links = links "<hyperlink ref=\"I" r "\" r:id=\"rId" nrel "\"/>"
            rels = rels "<Relationship Id=\"rId" nrel "\" Type=\"" REL "hyperlink\" Target=\"" xesc(C_url[i]) "\" TargetMode=\"External\"/>"
        }
    }
    out(f, "</sheetData><autoFilter ref=\"A" hr ":I" last "\"/><hyperlinks>" links "</hyperlinks>")
    out(f, "<pageMargins left=\"0.5\" right=\"0.5\" top=\"0.75\" bottom=\"0.75\" header=\"0.3\" footer=\"0.3\"/></worksheet>")
    close(f)
    out(rf, head "<Relationships xmlns=\"" NS_PKG "\">" rels "</Relationships>"); close(rf)

    # ---------- テストケースごとのシート ----------
    ctypes = ""; nimg_total = 0
    for (i = 1; i <= nc; i++) {
        sn = i + 1
        f = T "/xl/worksheets/sheet" sn ".xml"; rf = T "/xl/worksheets/_rels/sheet" sn ".xml.rels"
        df = T "/xl/drawings/drawing" i ".xml"; drf = T "/xl/drawings/_rels/drawing" i ".xml.rels"
        body = ""; merges = ""; nmerge = 0; links = ""; rels = ""; nrel = 0
        body = body row(1, cs("A1", 9, C_order[i] ". " C_name[i] "  #" C_no[i]) cs("D1", stright(C_status[i]), stname(C_status[i])))
        r = 2
        if (C_warn[i] != "") {
            body = body row(r, cs("A" r, 13, "⚠ " C_warn[i]), 32); merges = merges "<mergeCell ref=\"A" r ":D" r "\"/>"; nmerge++; r++
        }
        lab[1] = L["time"];     val[1] = C_start[i] " 〜 " C_end[i]
        lab[2] = L["duration"]; val[2] = C_dur[i]
        lab[3] = "URL";         val[3] = C_url[i]
        nlab = (i in C_sumlabel) ? 4 : 3   # summary の行が無ければ、要約の行を出さない（既定は出さない）
        if (nlab == 4) { lab[4] = (C_sumlabel[i] != "" && C_sumlabel[i] != "-") ? C_sumlabel[i] : L["summary"]; val[4] = C_sum[i] }
        for (j = 1; j <= nlab; j++) {
            ht = ""
            if (j == 4) { n = nlines(val[j], 70); ht = 15 * (n < 2 ? 2 : n) }
            body = body row(r, cs("A" r, 14, lab[j]) cs("B" r, (j == 3 && val[j] != "") ? 16 : 15, val[j]), ht)
            merges = merges "<mergeCell ref=\"B" r ":D" r "\"/>"; nmerge++
            if (j == 3 && val[j] != "") {
                nrel++; links = links "<hyperlink ref=\"B" r "\" r:id=\"rId" nrel "\"/>"
                rels = rels "<Relationship Id=\"rId" nrel "\" Type=\"" REL "hyperlink\" Target=\"" xesc(val[j]) "\" TargetMode=\"External\"/>"
            }
            r++
        }
        body = body row(r, cs("A" r, 17, L["back"]))
        links = links "<hyperlink ref=\"A" r "\" location=\"" xesc(qsheet(L["list"]) "!A1") "\" display=\"" xesc(L["back"]) "\"/>"
        r += 2
        cells = ""; for (j = 1; j <= 4; j++) cells = cells cs(COL[j] r, 3, SCOLS[j]); body = body row(r, cells)
        freeze = r + 1; r++
        anchors = ""; drels = ""; nimg = 0
        for (k = 1; k <= ns[i]; k++) {
            fl = S_flags[i, k]; fail = has(fl, "f"); txt = S_text[i, k]; err = S_err[i, k]
            blank = has(fl, "b") || (txt == "" && !has(fl, "s"))
            num = has(fl, "o") ? "" : S_num[i, k]
            if (blank) txt = L["blank"]
            tst = fail ? 25 : (blank || has(fl, "c")) ? 20 : has(fl, "s") ? 21 : 19
            height = 20
            img = S_img[i, k]
            if (img != "" && img != "-" && (img in media)) {
                m = media[img]; w = imw[m]; h = imh[m]
                # 横長は幅 360px。縦長（スマホの画面）は、行の高さの上限（409pt）に収まるよう高さ 530px に合わせる（Python 版と同じ）
                dw = 360; dh = int(h * 360 / w + 0.5)
                if (dh > 530) { dh = 530; dw = int(w * 530 / h + 0.5) }
                height = (dh + 8) * 0.75 + 6   # 画像の上下に 4px ずつ余白
                nimg++
                # セルの上・左から 4px（38100 EMU）内側に置き、罫線に重ねない
                anchors = anchors "<xdr:oneCellAnchor><xdr:from><xdr:col>1</xdr:col><xdr:colOff>38100</xdr:colOff><xdr:row>" r - 1 "</xdr:row><xdr:rowOff>38100</xdr:rowOff></xdr:from>" \
                    "<xdr:ext cx=\"" dw * 9525 "\" cy=\"" dh * 9525 "\"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id=\"" nimg + 1 "\" name=\"Picture " nimg "\"/><xdr:cNvPicPr><a:picLocks noChangeAspect=\"1\"/></xdr:cNvPicPr></xdr:nvPicPr>" \
                    "<xdr:blipFill><a:blip r:embed=\"rId" nimg "\"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>" \
                    "<xdr:spPr><a:xfrm><a:off x=\"0\" y=\"0\"/><a:ext cx=\"" dw * 9525 "\" cy=\"" dh * 9525 "\"/></a:xfrm><a:prstGeom prst=\"rect\"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor>"
                drels = drels "<Relationship Id=\"rId" nimg "\" Type=\"" REL "image\" Target=\"../media/" m "\"/>"
            }
            if (err != "") { e = 15 * nlines(err, 40) + 10; if (e > height) height = e }
            t = 15 * (int(clen(txt) / 34) + 1) + 6; if (t > height) height = t
            if (height > 409) height = 409
            body = body row(r, cs("A" r, fail ? 24 : 18, num) cs("B" r, fail ? 26 : 23, "") cs("C" r, tst, txt) cs("D" r, fail ? 27 : 22, err), height)
            r++
        }
        out(f, head "<worksheet xmlns=\"" NS_MAIN "\" xmlns:r=\"" NS_R "\"><sheetPr><pageSetUpPr fitToPage=\"1\"/></sheetPr>")
        out(f, "<sheetViews><sheetView showGridLines=\"0\" workbookViewId=\"0\"><pane ySplit=\"" freeze - 1 "\" topLeftCell=\"A" freeze "\" activePane=\"bottomLeft\" state=\"frozen\"/></sheetView></sheetViews>")
        out(f, "<sheetFormatPr defaultRowHeight=\"15\"/><cols><col min=\"1\" max=\"1\" width=\"14\" customWidth=\"1\"/><col min=\"2\" max=\"2\" width=\"52\" customWidth=\"1\"/><col min=\"3\" max=\"4\" width=\"48\" customWidth=\"1\"/></cols>")
        out(f, "<sheetData>" body "</sheetData><mergeCells count=\"" nmerge "\">" merges "</mergeCells><hyperlinks>" links "</hyperlinks>")
        out(f, "<pageMargins left=\"0.5\" right=\"0.5\" top=\"0.75\" bottom=\"0.75\" header=\"0.3\" footer=\"0.3\"/>")
        out(f, "<pageSetup orientation=\"landscape\" fitToWidth=\"1\" fitToHeight=\"0\"/>")
        if (nimg > 0) {
            nrel++; out(f, "<drawing r:id=\"rId" nrel "\"/>")
            rels = rels "<Relationship Id=\"rId" nrel "\" Type=\"" REL "drawing\" Target=\"../drawings/drawing" i ".xml\"/>"
            out(df, head "<xdr:wsDr xmlns:xdr=\"http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing\" xmlns:a=\"http://schemas.openxmlformats.org/drawingml/2006/main\" xmlns:r=\"" NS_R "\">" anchors "</xdr:wsDr>")
            close(df)
            out(drf, head "<Relationships xmlns=\"" NS_PKG "\">" drels "</Relationships>"); close(drf)
            ctypes = ctypes "<Override PartName=\"/xl/drawings/drawing" i ".xml\" ContentType=\"application/vnd.openxmlformats-officedocument.drawing+xml\"/>"
        }
        out(f, "</worksheet>"); close(f)
        out(rf, head "<Relationships xmlns=\"" NS_PKG "\">" rels "</Relationships>"); close(rf)
        nimg_total += nimg
    }

    # ---------- ブック・種類の一覧 ----------
    f = T "/xl/workbook.xml"; wr = T "/xl/_rels/workbook.xml.rels"
    sheets = "<sheet name=\"" xesc(L["list"]) "\" sheetId=\"1\" r:id=\"rId1\"/>"
    wrels = "<Relationship Id=\"rId1\" Type=\"" REL "worksheet\" Target=\"worksheets/sheet1.xml\"/>"
    for (i = 1; i <= nc; i++) {
        sheets = sheets "<sheet name=\"" xesc(C_sheet[i]) "\" sheetId=\"" i + 1 "\" r:id=\"rId" i + 1 "\"/>"
        wrels = wrels "<Relationship Id=\"rId" i + 1 "\" Type=\"" REL "worksheet\" Target=\"worksheets/sheet" i + 1 ".xml\"/>"
        ctypes = ctypes "<Override PartName=\"/xl/worksheets/sheet" i + 1 ".xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>"
    }
    wrels = wrels "<Relationship Id=\"rId" nc + 2 "\" Type=\"" REL "styles\" Target=\"styles.xml\"/>"
    out(f, head "<workbook xmlns=\"" NS_MAIN "\" xmlns:r=\"" NS_R "\"><bookViews><workbookView/></bookViews><sheets>" sheets "</sheets>")
    out(f, "<definedNames><definedName name=\"_xlnm._FilterDatabase\" localSheetId=\"0\" hidden=\"1\">" xesc(qsheet(L["list"])) "!$A$" hr ":$I$" last "</definedName></definedNames></workbook>")
    close(f)
    out(wr, head "<Relationships xmlns=\"" NS_PKG "\">" wrels "</Relationships>"); close(wr)
    f = T "/[Content_Types].xml"
    out(f, head "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\">")
    out(f, "<Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/>")
    out(f, "<Default Extension=\"png\" ContentType=\"image/png\"/><Default Extension=\"jpeg\" ContentType=\"image/jpeg\"/><Default Extension=\"jpg\" ContentType=\"image/jpeg\"/>")
    out(f, "<Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/>")
    out(f, "<Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>")
    out(f, "<Override PartName=\"/xl/styles.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml\"/>")
    out(f, ctypes "</Types>"); close(f)

    # ---------- PDF 用の HTML ----------
    f = T "/report.html"
    out(f, "<!doctype html><html><head><meta charset=\"utf-8\"><title>" xesc(TITLE) "</title><style>")
    out(f, "@page{size:A4 landscape;margin:10mm}body{font-family:'Hiragino Sans','Yu Gothic','Meiryo','Noto Sans JP',sans-serif;font-size:9pt}")
    out(f, "section{page-break-after:always}section:last-child{page-break-after:auto}h1{font-size:12pt;margin:0 0 6px}")
    out(f, "table{border-collapse:collapse;width:100%;table-layout:fixed}td,th{border:1px solid #bbb;padding:3px 5px;vertical-align:top;word-break:break-word}")
    out(f, "th{background:#eee;text-align:center}tr{page-break-inside:avoid}img{display:block;max-width:100%;max-height:62mm}a{color:#1a5fb4}")
    out(f, ".plain td{border:none;padding:1px 5px}.ok{color:#3DA85C;font-weight:bold}.failed{color:#DB3645;font-weight:bold}.other{color:#666;font-weight:bold}")
    out(f, ".fail td{background:#FFEBED}.gray{color:#666;font-style:italic}.lab{color:#666;font-weight:bold;width:14%}.warn{background:#FFF4CC;color:#8A5A00;font-weight:bold;padding:4px 6px;margin-bottom:4px}")
    out(f, ".more{color:#666;font-size:8pt}.c{text-align:center}</style></head><body>")
    out(f, "<section id=\"s0\"><h1>" hesc(L["list"]) "</h1><table class=\"plain\"><tr><td style=\"font-size:14pt;font-weight:bold\">" hesc(L["title"]) "</td></tr>")
    out(f, "<tr><td>" hesc(meta["org"] " / " meta["project"] (meta["browser"] != "" ? " / " meta["browser"] : "")) "</td></tr><tr><td>" hesc(L["batch"] " #" meta["batch"] "　　" L["created"] ": " meta["created"]) "</td></tr>")
    out(f, "<tr><td style=\"font-weight:bold\">" hesc(summary_line) "</td></tr></table><br><table><colgroup>")
    for (j = 1; j <= 9; j++) out(f, "<col style=\"width:" sprintf("%.1f", W[j] / 176 * 100) "%\">")
    out(f, "</colgroup><tr>"); for (j = 1; j <= 9; j++) out(f, "<th>" hesc(COLS[j]) "</th>"); out(f, "</tr>")
    for (i = 1; i <= nc; i++) {
        cl = C_status[i] == "ok" ? "ok" : (C_status[i] == "failed" ? "failed" : "other")
        out(f, "<tr><td>" C_order[i] "</td><td>" hesc(C_name[i]) "</td><td>" C_no[i] "</td><td class=\"c " cl "\">" hesc(stname(C_status[i])) "</td>")
        out(f, "<td>" hesc(C_start[i]) "</td><td>" hesc(C_end[i]) "</td><td>" hesc(C_dur[i]) "</td><td><a href=\"#s" i "\">" hesc(L["to_sheet"]) "</a></td>")
        out(f, "<td>" (C_url[i] != "" ? "<a href=\"" xesc(C_url[i]) "\">" hesc(L["open"]) "</a>" : "") "</td></tr>")
    }
    out(f, "</table></section>")
    for (i = 1; i <= nc; i++) {
        cl = C_status[i] == "ok" ? "ok" : (C_status[i] == "failed" ? "failed" : "other")
        out(f, "<section id=\"s" i "\"><h1>" hesc(C_sheet[i]) "</h1>")
        out(f, "<table class=\"plain\"><tr><td style=\"font-size:12pt;font-weight:bold\">" hesc(C_order[i] ". " C_name[i] "  #" C_no[i]) "</td><td class=\"" cl "\" style=\"text-align:right\">" hesc(stname(C_status[i])) "</td></tr></table>")
        if (C_warn[i] != "") out(f, "<div class=\"warn\">" hesc("⚠ " C_warn[i]) "</div>")
        hassum = (i in C_sumlabel)
        if (hassum) lab4 = (C_sumlabel[i] != "" && C_sumlabel[i] != "-") ? C_sumlabel[i] : L["summary"]
        out(f, "<table><tr><td class=\"lab\">" hesc(L["time"]) "</td><td>" hesc(C_start[i] " 〜 " C_end[i]) "</td></tr>")
        out(f, "<tr><td class=\"lab\">" hesc(L["duration"]) "</td><td>" hesc(C_dur[i]) "</td></tr>")
        out(f, "<tr><td class=\"lab\">URL</td><td><a href=\"" xesc(C_url[i]) "\">" hesc(C_url[i]) "</a></td></tr>")
        if (hassum) out(f, "<tr><td class=\"lab\">" hesc(lab4) "</td><td>" hesc(C_sum[i]) "</td></tr>")
        out(f, "</table>")
        out(f, "<p><a href=\"#s0\">" hesc(L["back"]) "</a></p>")
        out(f, "<table><colgroup><col style=\"width:8%\"><col style=\"width:32%\"><col style=\"width:30%\"><col style=\"width:30%\"></colgroup><tr>")
        for (j = 1; j <= 4; j++) out(f, "<th>" hesc(SCOLS[j]) "</th>"); out(f, "</tr>")
        lastk = ns[i]   # 表の最後に続く空行（画像なし）は出さない
        while (lastk > 1 && (has(S_flags[i, lastk], "b") || S_text[i, lastk] == "") && !has(S_flags[i, lastk], "s") && (S_img[i, lastk] == "" || S_img[i, lastk] == "-")) lastk--
        for (k = 1; k <= lastk; k++) {
            fl = S_flags[i, k]; fail = has(fl, "f"); txt = S_text[i, k]; err = S_err[i, k]
            blank = has(fl, "b") || (txt == "" && !has(fl, "s"))
            if (blank) txt = L["blank"]
            tcl = (blank || has(fl, "c")) ? " class=\"gray\"" : has(fl, "s") ? " style=\"font-weight:bold\"" : ""
            img = S_img[i, k]; ih = ""
            if (img != "" && img != "-" && (img in media)) ih = "<img src=\"xl/media/" media[img] "\">"
            if (err != "" && !FULLERR && index(err, "\n") > 0) eh = hesc(firstline(err)) "<br><span class=\"more\">" hesc(L["more"]) "</span>"
            else eh = hesc(err)
            out(f, "<tr" (fail ? " class=\"fail\"" : "") "><td class=\"c\"" (fail ? " style=\"color:#DB3645;font-weight:bold\"" : "") ">" (has(fl, "o") ? "" : hesc(S_num[i, k])) "</td><td>" ih "</td><td" tcl ">" hesc(txt) "</td><td>" eh "</td></tr>")
        }
        out(f, "</table></section>")
    }
    out(f, "</body></html>"); close(f)
    printf "%d test cases, %d steps, %d images\n", nc, total_steps(), nimg_total
}
function total_steps(    i, s) { s = 0; for (i = 1; i <= nc; i++) s += ns[i]; return s }
