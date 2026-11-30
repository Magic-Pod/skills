#!/bin/bash
# 一括実行のテスト結果を Excel・PDF にする（Python を使わない版）。
# Claude が書いた report.tsv（形は SKILL.md の「report.tsv の書き方」）から作る。
# 使うもの：bash・awk・zip（または tar）。PDF には Chrome か Edge。Mac では画像を sips で軽くする。
#   Mac・Linux・Windows の Git Bash（Claude Code の Windows 版が使うもの）で動く想定。
#
# 使い方: bash build_report.sh <report.tsv> [--xlsx <出力.xlsx>] [--pdf <出力.pdf>]
#   画像のパスは report.tsv のあるフォルダからの相対パス
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$1"; shift
XLSX=""; PDF=""
while [ $# -gt 0 ]; do
  case "$1" in
    --xlsx) XLSX="$2"; shift 2 ;;
    --pdf) PDF="$2"; shift 2 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
[ -n "$XLSX$PDF" ] || { echo "--xlsx か --pdf を指定してください" >&2; exit 2; }
abspath() { case "$1" in /*) echo "$1" ;; *) echo "$(pwd)/$1" ;; esac; }
SRC="$(abspath "$SRC")"; BASE="$(dirname "$SRC")"
# 間違った結果を出さないための確かめ：report.tsv が UTF-8 でない（NUL・置き換え文字 U+FFFD がある）ときは作らずに止める
[ -f "$SRC" ] || { echo "report.tsv が見つかりません: $SRC" >&2; exit 2; }
if [ "$(tr -d '\000' < "$SRC" | wc -c)" -ne "$(wc -c < "$SRC")" ] || grep -qF "$(printf '\357\277\275')" "$SRC"; then
  echo "report.tsv に文字化けがあります（UTF-8 で書かれていない）。この Excel は作らずに止めます。UTF-8（BOM なし）で書き直してください" >&2; exit 2
fi
[ -n "$XLSX" ] && XLSX="$(abspath "$XLSX")"
[ -n "$PDF" ] && PDF="$(abspath "$PDF")"
for o in "$XLSX" "$PDF"; do [ -n "$o" ] && mkdir -p "$(dirname "$o")"; done

T="$(mktemp -d)"
if [ -n "${KEEP_WORK:-}" ]; then echo "work: $T"; else trap 'rm -rf "$T"' EXIT; fi   # KEEP_WORK=1 で中身を残す（確認用）
mkdir -p "$T/_rels" "$T/xl/_rels" "$T/xl/worksheets/_rels" "$T/xl/drawings/_rels" "$T/xl/media"

# ---------- 画像：軽くして（Mac のみ）大きさを調べる ----------
img_size() {  # 幅 高さ
  local s
  s="$(file "$1" 2>/dev/null | grep -oE '[0-9]+ ?x ?[0-9]+' | tail -1 | tr -d ' ' || true)"
  if [ -n "$s" ]; then echo "${s%x*} ${s#*x}"; return; fi
  # file が無いとき：PNG なら頭のバイトから読む
  od -An -tu1 -j16 -N8 "$1" 2>/dev/null | awk '{print $1*16777216+$2*65536+$3*256+$4, $5*16777216+$6*65536+$7*256+$8}'
}
: > "$T/imgs.tsv"
n=0
awk -F'\t' '$1=="step" && $4!="" && $4!="-" {print $4}' "$SRC" | awk '!seen[$0]++' > "$T/imglist"
while IFS= read -r rel; do
  src="$BASE/$rel"
  [ -f "$src" ] || { echo "画像がありません: $rel" >&2; continue; }
  n=$((n + 1))
  if command -v sips >/dev/null 2>&1; then
    m="image$n.jpeg"
    # 幅 540px（表示 360px の 1.5 倍）・画質 60（sips の 60 は Python 版の 75 とほぼ同じ大きさ。文字が読める）
    w="$(sips -g pixelWidth "$src" 2>/dev/null | awk '/pixelWidth/{print $2}')"
    h="$(sips -g pixelHeight "$src" 2>/dev/null | awk '/pixelHeight/{print $2}')"
    fmt="$(sips -g format "$src" 2>/dev/null | awk '/format/{print $2}')"
    # 縦長（表示で高さが 530px を超える）は、高さ 795px（表示 530px の 1.5 倍）に合わせる
    if [ $(( ${h:-0} * 360 )) -gt $(( ${w:-1} * 530 )) ] && [ "${h:-0}" -gt 795 ]; then
      sips -s format jpeg -s formatOptions 60 --resampleHeight 795 "$src" --out "$T/xl/media/$m" >/dev/null
    elif [ "${w:-0}" -gt 540 ]; then
      sips -s format jpeg -s formatOptions 60 --resampleWidth 540 "$src" --out "$T/xl/media/$m" >/dev/null
    elif [ "$fmt" = "jpeg" ]; then
      cp "$src" "$T/xl/media/$m"   # もう小さい JPEG は、そのまま（作り直すと重くなる）
    else
      sips -s format jpeg -s formatOptions 60 "$src" --out "$T/xl/media/$m" >/dev/null
    fi
  else
    ext="${src##*.}"; ext="$(echo "$ext" | tr 'A-Z' 'a-z')"; [ "$ext" = "jpg" ] && ext="jpeg"
    m="image$n.$ext"; cp "$src" "$T/xl/media/$m"
  fi
  read -r w h <<< "$(img_size "$T/xl/media/$m")"
  printf '%s\t%s\t%s\t%s\n' "$rel" "$m" "${w:-1600}" "${h:-1000}" >> "$T/imgs.tsv"
done < "$T/imglist"

# ---------- XML と HTML を作る ----------
cp "$HERE/styles.xml" "$T/xl/styles.xml"
cat > "$T/_rels/.rels" <<'EOF'
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>
EOF
TITLE="$(basename "${PDF:-$XLSX}")"; TITLE="${TITLE%.*}"
FULLERR=0; [ -z "$XLSX" ] && FULLERR=1   # Excel を作らないときは、PDF にエラーの全文を出す
LC_ALL=C awk -v T="$T" -v IMGS="$T/imgs.tsv" -v TITLE="$TITLE" -v FULLERR="$FULLERR" -f "$HERE/report.awk" "$SRC"

# ---------- Excel（zip にまとめる） ----------
if [ -n "$XLSX" ]; then
  rm -f "$XLSX" "$XLSX.zip"
  ( cd "$T"
    if command -v zip >/dev/null 2>&1; then
      zip -X -D -r -q "$XLSX.zip" '[Content_Types].xml' _rels xl
    elif [ -x /c/Windows/System32/tar.exe ]; then
      /c/Windows/System32/tar.exe -a -cf "$(cygpath -w "$XLSX.zip")" '[Content_Types].xml' _rels xl
    elif tar --version 2>/dev/null | grep -q bsdtar; then
      # bsdtar（Mac の標準の tar）は zip の形で書ける。GNU tar（Linux）は zip を作れないので使わない
      tar -a -cf "$XLSX.zip" '[Content_Types].xml' _rels xl
    else
      echo "Excel を作れません：zip コマンドがありません（この環境の tar は zip の形で書けません）。zip を入れてから、もう一度実行してください" >&2
      exit 1
    fi )
  # 中身が zip の形か確かめる（先頭が PK でなければ、Excel で開けない壊れたファイルになっている）
  if [ "$(head -c 2 "$XLSX.zip" 2>/dev/null)" != "PK" ]; then
    rm -f "$XLSX.zip"; echo "Excel を作れませんでした（zip の形で書けませんでした）" >&2; exit 1
  fi
  mv "$XLSX.zip" "$XLSX"
  echo "Excel: $XLSX ($(du -k "$XLSX" | cut -f1) KB)"
fi

# ---------- PDF（Chrome か Edge で印刷） ----------
if [ -n "$PDF" ]; then
  B=""
  for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
           "/c/Program Files/Google/Chrome/Application/chrome.exe" \
           "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" \
           "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" \
           "/c/Program Files/Microsoft/Edge/Application/msedge.exe"; do
    [ -x "$c" ] && { B="$c"; break; }
  done
  if [ -z "$B" ]; then
    for c in google-chrome chromium chromium-browser microsoft-edge; do command -v "$c" >/dev/null 2>&1 && { B="$c"; break; }; done
  fi
  HTML="$T/report.html"; OUTP="$PDF"
  if command -v cygpath >/dev/null 2>&1; then URL="file:///$(cygpath -m "$HTML")"; OUTP="$(cygpath -w "$PDF")"; else URL="file://$HTML"; fi
  rm -f "$PDF"  # 前の PDF が残っていると、作れなかったのに作れたように見えるので消す
  WHY="Chrome・Edge が見つかりませんでした"
  if [ -n "$B" ]; then
    RC=0; "$B" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUTP" "$URL" >/dev/null 2>&1 || RC=$?
    WHY="ブラウザが PDF を作れませんでした（終了コード ${RC}。AI ツールのサンドボックスの中では落ちることがあります。追加の権限で実行し直してください）"
  fi
  if [ -s "$PDF" ]; then
    echo "PDF: $PDF ($(du -k "$PDF" | cut -f1) KB)"
  else
    # PDF ができなかったとき：HTML と画像を残す（ブラウザで開いて印刷すれば PDF になる）
    KEEP="${PDF%.*}_html"; rm -rf "$KEEP"; mkdir -p "$KEEP/xl"
    cp "$HTML" "$KEEP/report.html"; [ -d "$T/xl/media" ] && cp -R "$T/xl/media" "$KEEP/xl/"
    echo "${WHY}。${KEEP}/report.html をブラウザで開いて印刷してください"
  fi
fi
