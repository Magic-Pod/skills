#!/bin/bash
# HTML のレポートを ブラウザ（Chrome・Edge。画面なし）で開いて、結果のファイルと画像を書き出す（OS の標準の機能だけで動く）
# Mac 用
#
# 使い方:
#   bash run.sh <HTML ファイル> "<?の後ろに付ける設定。例 store=...&org=...>" <出力フォルダ> <画像の名前（拡張子なし）> [png]
#   bash run.sh --check    … ブラウザを画面なしで動かせるかだけを、小さなページで試す（作業に入る前に1回。成功すると OK の行を出す）
# 出力フォルダにできるもの:
#   <ページが結果として置いたもの>.json / .txt（例 result.json・thread.txt）
#   png を付けたとき <画像の名前>.png
#   うまくいかなかったとき error.json（終了コード 1）
set -euo pipefail
CHECK=""; CHECKDIR=""
if [ "${1:-}" = "--check" ]; then
  # 試し：JavaScript で結果を置くだけの小さなページを作り、ふだんと同じ流れ（結果の書き出し＋画像）で動かす
  CHECK=1; CHECKDIR="$(mktemp -d)"
  printf '%s\n' '<!doctype html><html><head><meta charset="utf-8"><title>h=200</title></head><body>check<script>' \
    'var s=document.createElement("script");s.type="application/json";s.id="out:check";s.textContent="{\"ok\":true}";document.body.appendChild(s);' \
    '</script></body></html>' > "$CHECKDIR/check.html"
  HTML="$CHECKDIR/check.html"; QUERY="check=1"; OUT="$CHECKDIR/out"; NAME="check"; PNG="png"
else
  HTML="$1"; QUERY="$2"; OUT="$3"; NAME="$4"; PNG="${5:-}"
fi

# ブラウザ：CHROME の指定がなければ、Chrome → Microsoft Edge → Chromium → Brave の順に、決まった場所を探す
if [ -n "${CHROME:-}" ]; then
  [ -x "$CHROME" ] || { echo "CHROME に指定したブラウザが見つかりません（実行できません）: $CHROME" >&2; exit 1; }
else
  CANDIDATES=()
  for APP in "Google Chrome.app/Contents/MacOS/Google Chrome" "Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
             "Chromium.app/Contents/MacOS/Chromium" "Brave Browser.app/Contents/MacOS/Brave Browser"; do
    CANDIDATES+=("/Applications/$APP" "$HOME/Applications/$APP")
  done
  TRIED=""
  for C in "${CANDIDATES[@]}"; do
    if [ -x "$C" ]; then CHROME="$C"; break; fi
    TRIED="$TRIED
  $C"
  done
  if [ -z "${CHROME:-}" ]; then
    echo "画像や集計に使うブラウザ（Chrome・Microsoft Edge・Chromium・Brave のどれか）が見つかりません。探した場所:$TRIED
ほかの場所にあるときは CHROME=<ブラウザの場所> bash run.sh ... で指定してください" >&2
    exit 1
  fi
fi
mkdir -p "$OUT"
rm -f "$OUT/error.json"  # 前の実行で残ったエラーのファイルを、今回の失敗と取り違えないように消す
HTML="$(cd "$(dirname "$HTML")" && pwd)/$(basename "$HTML")"
# URL に入れるときに意味が変わる文字（% + # ? 空白）を、%xx の形に直す。
# 例：保存先の場所に「+」があると、ページでは空白として読まれ、別の場所を探してしまう
urlenc() { printf '%s' "$1" | sed -e 's/%/%25/g' -e 's/+/%2B/g' -e 's/#/%23/g' -e 's/?/%3F/g' -e 's/ /%20/g'; }
# 設定は「名前=値」を & でつないだもの。値ごとに直す（値の中の & は区切りと見分けられないので使えない）
NEWQ=""
PARTS=()
[ -n "$QUERY" ] && IFS='&' read -r -a PARTS <<< "$QUERY"
# bash 3.2 では、空の配列を "${PARTS[@]}" と書くと unbound variable で止まるので、この書き方にする
for P in ${PARTS[@]+"${PARTS[@]}"}; do
  [ -z "$P" ] && continue
  K="${P%%=*}"; V="${P#*=}"
  NEWQ="${NEWQ:+$NEWQ&}${K}=$(urlenc "$V")"
done
QUERY="$NEWQ"
URL="file://$(urlenc "$HTML")?${QUERY}"
PROFILE="$(mktemp -d)"; ERRLOG="$(mktemp)"; TIMEDOUT="$(mktemp -u)"; trap 'rm -rf "$PROFILE" "$ERRLOG" "$TIMEDOUT" ${CHECKDIR:+"$CHECKDIR"}' EXIT
# ブラウザが終わらないとき（応答しないページ・ダイアログなど）に、いつまでも待たないよう、この秒数で止める
TIMEOUT_SEC="${RUN_TIMEOUT:-120}"
chrome() {
  "$CHROME" --headless=new --user-data-dir="$PROFILE" --allow-file-access-from-files --hide-scrollbars \
    --force-color-profile=srgb --virtual-time-budget=5000 "$@" 2>>"$ERRLOG" &
  local pid=$! rc=0
  # 見張り：出力を /dev/null にする（呼び出し側の出力のつながりを開いたままにして、待たせないため）。
  # 止めるときは、中の sleep も一緒に止める
  ( sleep "$TIMEOUT_SEC" & SLEEP=$!; trap 'kill "$SLEEP" 2>/dev/null; exit 0' TERM; wait "$SLEEP"; : > "$TIMEDOUT"; kill "$pid" 2>/dev/null ) >/dev/null 2>&1 </dev/null &
  local watch=$!
  wait "$pid" 2>/dev/null || rc=$?  # 止めたときの「Terminated」の行は出さない
  kill "$watch" 2>/dev/null || true; wait "$watch" 2>/dev/null || true
  return "$rc"
}

# 日本語の文の中の変数は、必ず ${名前} と波括弧で囲む。
# macOS 標準の bash 3.2 は、$CHROME） のように全角文字が続くと、その一部まで変数名として読み、unbound variable で止まる
# ブラウザが動かなかったときに、理由に合った文を出して止める。$1＝ブラウザの終了コード、$2＝前に付ける文
# 終了コードが 128 以上＝ブラウザが途中で落ちた（Abort trap: 6 は 134）。AI ツールのサンドボックス（実行の制限）の中で起きやすい
headless_fail() {
  if [ -e "$TIMEDOUT" ]; then
    echo "${2}ブラウザ（画面なし）が ${TIMEOUT_SEC} 秒たっても終わらなかったので止めました。もう一度実行してください。続くときは、前に RUN_TIMEOUT=<秒> を付けて長くしてください（使ったブラウザ: ${CHROME}）" >&2
  elif [ "$1" -ge 128 ]; then
    echo "${2}ブラウザ（画面なし）が起動の途中で終了しました（終了コード ${1}）。AI ツールのサンドボックス（実行の制限）の中では、ブラウザが止まることがあります。サンドボックスの外で（追加の権限で）同じコマンドをもう一度実行してください（使ったブラウザ: ${CHROME}）" >&2
  else
    echo "${2}ブラウザ（画面なし）が、結果を出さずに終わりました（終了コード ${1}）。下のブラウザのメッセージを確かめてください。メッセージに手がかりがなく、ほかのパソコンでは動くときは、会社の設定で画面なしの起動が禁止されている可能性があります（情報システムの担当の方に確認してください）（使ったブラウザ: ${CHROME}）" >&2
  fi
  if [ -s "$ERRLOG" ]; then echo "--- ブラウザが出したメッセージ（最後の5行）---" >&2; tail -n 5 "$ERRLOG" >&2; fi
  exit 1
}

# 1. ページを開いて、ページが置いた結果（<script id="out:名前">）をファイルに書き出す
RC=0; chrome --window-size=1200,2400 --dump-dom "$URL" > "$OUT/.dom.html" || RC=$?
# ページが結果を1つも置いていない＝ブラウザが動かなかった（会社の設定で画面なしの起動が禁止されているとき・サンドボックスで落ちたときなど）。成功のふりをせずに止める
if ! grep -q 'id="out:' "$OUT/.dom.html"; then rm -f "$OUT/.dom.html"; headless_fail "$RC" ""; fi
awk -v out="$OUT" '{ sub(/\r$/, ""); buf = buf $0 "\n" } END {
  s = buf
  while ((i = index(s, "<script type=\"")) > 0) {
    s = substr(s, i); j = index(s, ">"); tag = substr(s, 1, j)
    rest = substr(s, j + 1); k = index(rest, "</script>"); content = substr(rest, 1, k - 1); s = substr(rest, k + 9)
    if (match(tag, /id="out:[^"]*"/)) {
      id = substr(tag, RSTART + 8, RLENGTH - 9)
      if (tag ~ /application\/json/) ext = "json"; else { ext = (tag ~ /text\/html/) ? "html" : "txt"; gsub(/<\\\//, "</", content) }
      f = out "/" id "." ext
      if (index(id, "/")) { dir = f; sub(/\/[^\/]*$/, "", dir); system("mkdir -p \"" dir "\"") }
      printf "%s", content > f; close(f)
    }
  }
}' "$OUT/.dom.html"
HEIGHT="$(sed -n 's/.*<title>h=\([0-9]*\)<\/title>.*/\1/p' "$OUT/.dom.html" | head -1)"
rm -f "$OUT/.dom.html"
if [ -f "$OUT/error.json" ]; then cat "$OUT/error.json" >&2; exit 1; fi
# 間違った結果を出さないための確かめ：書き出した結果に文字化け（置き換え文字 U+FFFD）があれば、使わずに止める
BAD="$(find "$OUT" -type f \( -name '*.json' -o -name '*.txt' \) -exec grep -lF "$(printf '\357\277\275')" {} + 2>/dev/null | head -1 || true)"
if [ -n "$BAD" ]; then
  echo "書き出した結果に文字化けがあります（${BAD}）。この結果は使わずに止めます。記録や作業ファイルが UTF-8 で書かれているか確かめてください" >&2
  exit 1
fi

# 2. 画像（ページの高さに合わせて撮る）
if [ "$PNG" = "png" ]; then
  rm -f "$OUT/$NAME.png"
  RC=0; chrome --screenshot="$(cd "$OUT" && pwd)/$NAME.png" --window-size=1200,"${HEIGHT:-700}" --force-device-scale-factor=2 "$URL" >/dev/null || RC=$?
  if [ ! -s "$OUT/$NAME.png" ]; then headless_fail "$RC" "画像を作れませんでした。"; fi
  if [ -n "$CHECK" ]; then echo "OK: ブラウザを画面なしで動かせました（使ったブラウザ: ${CHROME}）"; else echo "$OUT/$NAME.png"; fi
fi
