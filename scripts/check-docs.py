#!/usr/bin/env python3
"""
スキルの書き方の決まりを確認する（CONTRIBUTING.md の Language / Adding a skill）。

  - README の English と日本語の両方の表に、すべてのスキルが載っているか
  - SKILL.md の description が「英語 / 日本語」の形になっているか
  - SKILL.md の description が 1,024 文字以内で、YAML として途中で切れない書き方になっているか
  - SKILL.md に「## 出力の言語」の節があるか（本文が日本語でも、成果物はユーザーの言語で出すため）

  python3 scripts/check-docs.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JA_CHARS = re.compile(r"[぀-ヿ㐀-鿿＀-￯]")
LATIN = re.compile(r"[A-Za-z]")
# Agent Skills の description の上限
MAX_DESCRIPTION = 1024
# 引用符なしの YAML の値の先頭に置けない文字
YAML_INDICATORS = tuple("-?:,[]{}#&*!|>'\"%@`")

errors = []


def read_description(skill_md: Path):
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("description:"):
            return line[len("description:"):].strip()
    return None


skills = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))

# README
readme = (ROOT / "README.md").read_text(encoding="utf-8")
if "## English" not in readme or "## 日本語" not in readme:
    errors.append("README.md に「## English」と「## 日本語」の見出しが必要です。")
else:
    ja_start = readme.index("## 日本語")
    en_start = readme.index("## English")
    sections = {
        "English": readme[en_start:ja_start] if en_start < ja_start else readme[en_start:],
        "日本語": readme[ja_start:en_start] if ja_start < en_start else readme[ja_start:],
    }
    for skill in skills:
        for label, text in sections.items():
            if not re.search(rf"^\|\s*`{re.escape(skill)}`\s*\|", text, re.MULTILINE):
                errors.append(f"README.md の {label} のスキル一覧の表に `{skill}` がありません。")

# description
for skill in skills:
    path = ROOT / "skills" / skill / "SKILL.md"
    raw = read_description(path)
    if raw is None:
        errors.append(f"{path.relative_to(ROOT)}: 1行の description が見つかりません。")
        continue
    quoted = len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "'\""
    desc = raw[1:-1] if quoted else raw
    if not quoted:
        # 引用符なしだと「 #」以降はコメント扱いで消え、「: 」は YAML の書き方の誤りになる
        if " #" in desc:
            errors.append(f"{path.relative_to(ROOT)}: description に「 #」（空白のあとの #）があると、そこから後ろが YAML のコメントとして消えます。# の前の空白をなくすか、別の書き方にしてください。")
        if ": " in desc:
            errors.append(f"{path.relative_to(ROOT)}: description に「: 」（コロンと空白）があると、YAML として読めません。別の書き方にしてください。")
        if desc.startswith(YAML_INDICATORS):
            errors.append(f"{path.relative_to(ROOT)}: description を記号（{desc[0]}）で始めると、YAML として正しく読めないことがあります。文字で始めてください。")
    if len(desc) > MAX_DESCRIPTION:
        errors.append(f"{path.relative_to(ROOT)}: description が {len(desc):,} 文字あります。{MAX_DESCRIPTION:,} 文字以内にしてください。")
    if " / " not in desc:
        errors.append(f"{path.relative_to(ROOT)}: description は「英語 / 日本語」の形にしてください（「 / 」で区切る）。")
        continue
    en, ja = desc.split(" / ", 1)
    if JA_CHARS.search(en) or not LATIN.search(en):
        errors.append(f"{path.relative_to(ROOT)}: description の「 / 」より前は英語だけにしてください。")
    if not JA_CHARS.search(ja):
        errors.append(f"{path.relative_to(ROOT)}: description の「 / 」より後ろに日本語を書いてください。")

# 出力の言語
for skill in skills:
    path = ROOT / "skills" / skill / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    if not re.search(r"^## 出力の言語\s*$", text, re.MULTILINE):
        errors.append(f"{path.relative_to(ROOT)}: 「## 出力の言語」の節がありません。ほかのスキルの SKILL.md からそのまま写してください（CONTRIBUTING.md の Language）。")

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"README とスキルの description は決まりどおりです（スキル {len(skills)} 個）。")
