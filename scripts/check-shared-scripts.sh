#!/usr/bin/env bash
#
# 複数のスキルに同じ中身で入れているスクリプトが、食い違っていないかを確認する。
# スキルは1つずつ単体で配布されるため、共通のスクリプトもスキルごとに持つ。片方だけ直すと見た目や動きがずれるので、ここで見つける。
#
#   bash scripts/check-shared-scripts.sh
set -uo pipefail

cd "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/.."

# 同じ中身にするファイルの組（スペース区切り）
# 今は共通のスクリプトはない。増えたら "<スキルAのファイル> <スキルBのファイル>" の形で足す
PAIRS=()

FAILED=0
for pair in ${PAIRS[@]+"${PAIRS[@]}"}; do
  read -r a b <<<"$pair"
  if [ ! -f "$a" ] || [ ! -f "$b" ]; then
    echo "見つからないファイルがあります: $a / $b" >&2
    FAILED=1
  elif ! cmp -s "$a" "$b"; then
    echo "中身が違います。両方を同じように直してください: $a / $b" >&2
    FAILED=1
  fi
done

if [ "$FAILED" -ne 0 ]; then
  exit 1
fi
echo "共通のスクリプトは、どのスキルでも同じ中身です。"
