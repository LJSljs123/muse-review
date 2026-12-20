#!/usr/bin/env python3
"""从题库 JSON 生成讲义：标准完整题目，答案填入/标记，主观题完整答案+解析。
输出：单片机知识点讲义.md + APK assets/lecture.js（按章分节）"""
import json, re, os

HOME = os.path.expanduser("~")
BANK = f"{HOME}/workspace/your_files/exam-review-app/单片机第1-3章题库.json"
MD_OUT = f"{HOME}/workspace/your_files/exam-review-app/单片机知识点讲义.md"
JS_OUT = f"{HOME}/workspace/exam-review-apk/assets/lecture.js"

data = json.load(open(BANK))["data"]
chapters = [c for c in data["chapters"] if c["subjectId"] == "s2"]
qs = data["questions"]
assert len(qs) == 222, len(qs)

CODE_START = re.compile(r"^\s*(#include|#define|sbit\b|bit\b|void\b|unsigned\b|char\b|int\b|uchar\b|uint\b|xdata\b|code\b|while\s*\(|for\s*\(|if\s*\(|else\b|switch\s*\(|case\s|default\s*:|return\b|[A-Za-z_]\w*\s*(\+\+|--|=[^=])|[{}]\s*(//.*)?$|P[0-3]\s*=|EA\s*=|EX[01]\s*=|ET[01]\s*=|IT[01]\s*=|IP\s*=|TMOD\s*=|TH[01]\s*=|TL[01]\s*=|TR[01]\s*=|Delay|delay|_crol_|DBYTE|XBYTE)")

def is_code_line(ln):
    s = ln.strip()
    if not s:
        return False
    # 中文占比高的是散文
    zh = len(re.findall(r"[一-鿿]", s))
    if zh > 12 and "//" not in s:
        return False
    return bool(CODE_START.match(ln))

def render_text_block(text):
    """散文段落 + 代码行自动进代码块，原样保留内容。"""
    out, code = [], []
    def flush():
        if code:
            out.append("```c\n" + "\n".join(code) + "\n```")
            code.clear()
    for ln in text.strip().split("\n"):
        if is_code_line(ln):
            code.append(ln.rstrip())
        else:
            flush()
            if ln.strip():
                out.append(ln.strip())
    flush()
    return "\n\n".join(out)

def fill_stem(q):
    stem, ans = q["stem"].strip(), q["answer"].strip()
    if q["id"] == "mcu-q122":  # 答案为整句，拆出两空
        parts = ["0FCH", "18H"]
    else:
        parts = [p.strip() for p in re.split(r"[；;]", ans) if p.strip()]
    blanks = re.findall(r"_{2,}", stem)
    assert len(blanks) == len(parts), (q["id"], len(blanks), parts, stem)
    for p in parts:
        stem = re.sub(r"_{2,}", f"**{p}**", stem, count=1)
    return stem

SUBTYPES = ["综合应用", "程序分析", "程序设计", "编程", "简答"]
def subtype_of(q):
    m = re.match(r"【([^】]*)】", q["stem"])
    lab = m.group(1) if m else ""
    for k in SUBTYPES:
        if k in lab:
            return "简答·自出题" if k == "简答" and "自出题" in lab else k
    return "简答"

def question_md(q, no):
    t = q["type"]
    lines = []
    if t == "fill":
        lines.append(f"#### {no}. {fill_stem(q)}")
    elif t == "single":
        lines.append(f"#### {no}. {q['stem'].strip()}")
        lines.append("")
        for i, opt in enumerate(q["options"]):
            letter = chr(65 + i)
            if letter == q["answer"].strip():
                lines.append(f"- **{letter}. {opt} ✓**")
            else:
                lines.append(f"- {letter}. {opt}")
    elif t == "judge":
        mark = "√" if q["answer"].strip() == "对" else "×"
        stem = q["stem"].strip()
        lines.append(f"#### {no}. {stem} **（{mark}）**")
        if mark == "×" and q.get("explanation"):
            lines.append("")
            lines.append(f"> 纠正：{q['explanation'].strip()}")
    else:  # essay 主观题：完整题干+参考答案+解析
        stem_lines = q["stem"].strip().split("\n")
        first = re.sub(r"^【[^】]*】\s*", "", stem_lines[0].strip())
        lines.append(f"#### {no}. 【{subtype_of(q)}】{first}")
        if len(stem_lines) > 1:
            lines.append("")
            lines.append(render_text_block("\n".join(stem_lines[1:])))
        if q.get("image"):
            lines.append("")
            lines.append(f"![电路图]({q['image']})")
        lines.append("")
        lines.append("**参考答案**")
        lines.append("")
        lines.append(render_text_block(q["answer"]))
        if q.get("explanation"):
            lines.append("")
            lines.append("**解析**")
            lines.append("")
            lines.append(render_text_block(q["explanation"]))
    return "\n".join(lines)

SECTIONS = [("fill", "填空题"), ("single", "单项选择题"), ("judge", "判断题"), ("essay", "主观题")]
CN = "一二三四"

sections_js = [{
    "title": "使用说明",
    "md": "# 单片机讲义（标准题目版）\n\n共 **222 题**，按章、按题型排列。\n\n"
          "- **填空题**：答案已填入空内并**加粗**，连题干一起读。\n"
          "- **单项选择题**：全部选项列出，正确选项**加粗带 ✓**。\n"
          "- **判断题**：题末标 **（√）/（×）**，错题附一句纠正。\n"
          "- **主观题**：题号后标类型（简答 / 程序分析 / 程序设计 / 编程 / 综合应用），完整题干 + 参考答案 + 解析，代码与引脚齐全。\n\n"
          "看完一章，点下方按钮成套刷本章全部题（填空→单选→判断→主观题）。\n",
}]
full = ["# 单片机讲义（标准题目版）\n\n共222题。填空答案填入空内加粗；单选正确选项加粗带✓；判断标√/×、错题附纠正；主观题完整答案+解析。\n"]

for ch in chapters:
    cqs = [q for q in qs if q["chapterId"] == ch["id"]]
    counts = {t: sum(1 for q in cqs if q["type"] == t) for t, _ in SECTIONS}
    summary = " · ".join(f"{name}{counts[t]}" for t, name in SECTIONS if counts[t])
    from collections import Counter
    sub = Counter(subtype_of(q) for q in cqs if q["type"] == "essay")
    if sub:
        summary += "（" + "、".join(f"{k}{v}" for k, v in sub.items()) + "）"
    body = [f"## {ch['name']}", "", f"> 本章共 {len(cqs)} 题：{summary}", ""]
    si = 0
    for t, name in SECTIONS:
        sub = [q for q in cqs if q["type"] == t]
        if not sub:
            continue
        body.append(f"### {CN[si]}、{name}（{len(sub)}题）")
        si += 1
        body.append("")
        for i, q in enumerate(sub, 1):
            body.append(question_md(q, i))
            body.append("")
    md = "\n".join(body).rstrip() + "\n"
    title = ch["name"].split(" ")[0]
    sections_js.append({"title": title, "md": md})
    full.append(md)

full_md = "\n".join(full)
open(MD_OUT, "w").write(full_md)
open(JS_OUT, "w").write("window.LECTURE=" + json.dumps(sections_js, ensure_ascii=False) + ";\n")
print("sections", len(sections_js), "md chars", len(full_md))
for s in sections_js:
    print(s["title"], len(s["md"]))
