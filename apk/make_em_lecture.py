#!/usr/bin/env python3
"""Convert 工程电磁场公式汇总.md (LaTeX) -> assets/lecture-em.js (Unicode, offline).

Formulas stay wrapped in $...$ so the app renderer can style them as .fx spans,
but the content inside is plain Unicode (no MathJax / no network needed).
"""
import json
import re
from pathlib import Path

ROOT = Path.home() / "workspace/exam-review-apk"
SRC = Path.home() / "workspace/your_files/exam-review-app/工程电磁场-前7章公式汇总.md"
OUT = ROOT / "assets/lecture-em.js"

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "varepsilon": "ε",
    "epsilon": "ε", "eta": "η", "theta": "θ", "lambda": "λ", "mu": "μ",
    "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "varphi": "φ",
    "phi": "φ", "omega": "ω", "Gamma": "Γ", "Psi": "Ψ", "Phi": "Φ",
    "Omega": "Ω", "nabla": "∇", "partial": "∂", "infty": "∞",
}
SYMBOLS = {
    "cdot": "·", "times": "×", "approx": "≈", "equiv": "≡", "propto": "∝",
    "pm": "±", "ge": "≥", "le": "≤", "gg": "≫", "ll": "≪", "to": "→",
    "leftrightarrow": "↔", "oint": "∮", "int": "∫", "sum": "∑",
    "perp": "⊥", "parallel": "∥",
}
FUNCS = {"cos", "sin", "tan", "cot", "ln", "min", "max", "Re", "Im"}
SUB = str.maketrans("0123456789+-=()aeoxhklmnpstijr", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣ")
SUP = str.maketrans("0123456789+-=()in", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁱⁿ")


def sub_sup(s, table, marker):
    if s and all(c in "0123456789+-=()aeoxhklmnpstijr" for c in s) and table is SUB:
        return s.translate(SUB)
    if s and all(c in "0123456789+-=()in" for c in s) and table is SUP:
        return s.translate(SUP)
    if len(s) == 1:
        return marker + s
    return marker + "(" + s + ")"


_ALL = list(GREEK) + list(SYMBOLS) + list(FUNCS)
# boundary-split only names that are not a prefix of another command
# (\le must not split \leftrightarrow, \int must not split \infty)
KNOWN = sorted([n for n in _ALL if not any(o != n and o.startswith(n) for o in _ALL)],
               key=len, reverse=True)


def tex(s):
    s = s.replace("\\|", "‖").replace("\\ ", " ")
    s = re.sub(r"\\frac(\d)(\d)", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\frac(\d)([A-Za-z])", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\frac(\d)\{", r"\\frac{\1}{", s)
    s = re.sub(r"\\sqrt\s*([A-Za-z0-9])", r"\\sqrt{\1}", s)
    s = re.sub(r"\\(?:mathbf|mathrm|boldsymbol)\s+([A-Za-z])", r"\1", s)
    # \cdot\mathbf A -> \cdotA after the line above; re-split known commands
    for name in KNOWN:
        s = re.sub(r"\\" + name + r"(?=[A-Za-z0-9])", "\\\\" + name + " ", s)
    s = re.sub(r"\\dot\s*\\([A-Za-z]+)", lambda m: "\\" + m.group(1) + "̇", s)
    s = re.sub(r"\\dot\s+([A-Za-z])", lambda m: m.group(1) + "̇", s)
    # iterative innermost-first replacements
    for _ in range(30):
        prev = s
        def frac(m):
            a, b = m.group(1), m.group(2)
            if re.search(r"[+\-×· ]", a) and not (a.startswith("(") and a.endswith(")")):
                a = f"({a})"
            if re.search(r"[+\- ]", b) or len(b) > 3:
                b = f"({b})"
            return f"{a}/{b}"
        s = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", frac, s)
        s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
        s = re.sub(r"\\(?:mathbf|mathrm|boldsymbol)\{([^{}]*)\}", r"\1", s)
        s = re.sub(r"\\dot\{([^{}]*)\}", lambda m: m.group(1) + "̇", s)
        s = re.sub(r"_\{([^{}]*)\}", lambda m: sub_sup(m.group(1), SUB, "_"), s)
        s = re.sub(r"\^\{([^{}]*)\}", lambda m: sub_sup(m.group(1), SUP, "^"), s)
        if s == prev:
            break
    s = re.sub(r"_([A-Za-z0-9])", lambda m: sub_sup(m.group(1), SUB, "_"), s)
    s = re.sub(r"\^([A-Za-z0-9*])", lambda m: "*" if m.group(1) == "*" else sub_sup(m.group(1), SUP, "^"), s)

    for name in KNOWN:  # \times\dot{H} -> \timesḢ joined during iteration
        s = re.sub(r"\\" + name + r"(?=[A-Za-z0-9])", "\\\\" + name + " ", s)

    def cmd(m):
        name = m.group(1)
        if name in GREEK:
            return GREEK[name]
        if name in SYMBOLS:
            return SYMBOLS[name]
        if name in FUNCS:
            return name
        return name
    s = re.sub(r"\\([A-Za-z]+)", cmd, s)
    s = s.replace("\\,", " ").replace("\\;", " ").replace("\\!", "")
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    # tidy: (1)/(2) style leftovers and spacing around operators
    s = s.replace("= ", "= ").replace(" =", " =")
    return s


def convert_line(line):
    return re.sub(r"\$([^$]+)\$", lambda m: "$" + tex(m.group(1)) + "$", line)


def main():
    md = SRC.read_text(encoding="utf-8")
    lines = [convert_line(l) for l in md.split("\n")]
    # split into sections on ## headings; preamble = 使用说明
    sections, cur_title, cur = [], "使用说明", []
    for l in lines:
        m = re.match(r"^##\s+(.*)$", l)
        if m:
            sections.append((cur_title, cur))
            cur_title, cur = m.group(1).strip(), [l]
        else:
            cur.append(l)
    sections.append((cur_title, cur))

    out = []
    for title, body in sections:
        text = "\n".join(body).strip("\n")
        text = re.sub(r"\n{3,}", "\n\n", text).strip()
        if title == "使用说明":
            # drop the H1 (rendered as section heading instead), keep scope notes
            text = re.sub(r"^#\s+.*\n", "## 工程电磁场公式汇总（对比学习版）\n", text)
            chip = "说明"
        elif title.startswith("分章索引"):
            chip = "索引"
            text = "## " + title + "\n" + text.split("\n", 1)[1] if "\n" in text else text
        else:
            m = re.match(r"组\s*(\d+)", title)
            chip = "组" + m.group(1) if m else title[:6]
        out.append({"title": title, "chip": chip, "md": text + "\n"})

    OUT.write_text("window.LECTURE_EM=" + json.dumps(out, ensure_ascii=False) + ";\n",
                   encoding="utf-8")
    print(f"sections={len(out)} chips={[o['chip'] for o in out]} bytes={OUT.stat().st_size}")
    leftover = [l for o in out for l in o["md"].split("\n") if "\\" in l]
    print("lines with backslash left:", len(leftover))
    for l in leftover[:5]:
        print(" ", l[:160])


if __name__ == "__main__":
    main()
