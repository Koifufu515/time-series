"""Build the English manuscript with the shared Xiamen University layout."""
import re
import subprocess

import pandas as pd

from ar_arx_timing import timing_table
from ar_arx_report import FORMULAS, ROOT, WORD_FONTS
from task3_report import inline, quote
from xmu_thesis_render import ASSETS

INLINE = re.compile(
    r'<sup><a href="#ref-(\d+)">\[\d+\]</a></sup>|\$([^$]+)\$|(?<!\*)\*([^*]+)\*(?!\*)'
)
EQUATIONS = {
    "2.1": FORMULAS["target"][0],
    "3.1": FORMULAS["ar"][0],
    "3.2": FORMULAS["arx"][0],
    "3.3": FORMULAS["aic"][0],
    "3.4": r'"RMSE" = sqrt(frac(1,N) sum_t e_t^2)',
    "3.5": FORMULAS["cw"][0],
    "3.6": r'Z_("CW") = frac(overline(d), sqrt(hat(Omega)/N))',
    "5.1": FORMULAS["difference"][0],
}
LIST_MARKER = re.compile(r"^(-|[1-9]\d*\.) ")
DISPLAY = {
    "s+h": r's+h <= t',
    "MAE": r'"MAE" = frac(1,N) sum_t abs(e_t)',
    "ME=": r'"ME" = frac(1,N) sum_t e_t',
    "Improvement": r'"Improvement"_h = 100 times (1-frac("Metric"_("ARX",h), "Metric"_("AR",h)))',
    "H_0": r'H_0: E(d_t) <= 0',
    "H_1": r'H_1: E(d_t) > 0',
    r"\hat{\Omega}": r'hat(Omega) = hat(gamma)_0 + 2 sum_(k=1)^(h-1) (1-k/h) hat(gamma)_k',
}
WIDTHS = {
    "2.1": (1.15, 1.6, .6, .9, 1.1, .85, .85, 1.05),
    "2.2": (1.65, .6, .95, 1.1, .95, 1.05),
    "3.1": (.9, .9, 1.15, 1.15, 1.15, .85, .85),
    "4.1": (1, .75, .8, .8, .9, 1.25, 1.25),
    "4.2": (.9, .6, .65, 1.35, .85, .9, 1.1),
    "4.3": (.9, 1.1, .6, .9, .9, 1.2, 1.2),
    "5.1": (.8, 1.55, .55, .9, .9, 1.15, 1.15, .9),
    "5.2": (1.15, 1.05, .55, 1.05, 1.05, .65, .85, .85),
}


def prose(line):
    parts = []
    end = 0
    for m in INLINE.finditer(line):
        if m.start() > end:
            parts.append(inline(line[end:m.start()]))
        if m[1]:
            parts.append(f'link(label("ref-{m[1]}"), super(text("[{m[1]}]")))')
        elif m[2]:
            expr = re.sub(r"\{([^{}]+)\}", r"(\1)", m[2])
            expr = expr.replace(r"\pi", "pi").replace(r"\Delta", "Delta").replace(r"\beta", "beta")
            expr = expr.replace("RSS", '"RSS"')
            parts.append(f'${expr}$')
        else:
            parts.append(f"emph({inline(m[3])})")
        end = m.end()
    if end < len(line):
        parts.append(inline(line[end:]))
    return " + ".join(parts) or "[]"


def content(text):
    caption = ""

    paragraphs = text.strip().split("\n\n")
    for i, par in enumerate(paragraphs):
        if par.startswith("$$\n"):
            expr = par.splitlines()[1]
            tag = re.search(r"\\tag\{([\d.]+)\}", expr)
            if tag:
                yield f'#math.equation(block: true, numbering: _ => [({tag[1]})], ${EQUATIONS[tag[1]]}$)'
            else:
                math = next(value for prefix, value in DISPLAY.items() if expr.startswith(prefix))
                yield f'#math.equation(block: true, numbering: none, ${math}$)'
        elif re.match(r"\*\*Table ", par):
            number, caption = re.fullmatch(r"\*\*Table ([\d.A]+)\. (.*?)\*\*", par).groups()
        elif par.startswith("|"):
            rows = [[c.strip() for c in line.strip("|").split("|")] for line in par.splitlines()]
            weights = WIDTHS.get(number, (1,) * len(rows[0])) if caption else (1, 1, 2)
            cols = ", ".join(f"{n}fr" for n in weights)
            heads = ", ".join(prose(c) for c in rows[0])
            cells = ", ".join(prose(c) for row in rows[2:] for c in row)
            tbl = f'three-line(({cols}), ({heads}), {cells})'
            if caption:
                custom = ', numbering: n => "A." + str(n)' if number.startswith("A") else ""
                yield f'#figure({tbl}, kind: table, supplement: [Table], caption: {prose(caption)}{custom})'
                caption = ""
            else:
                yield "#" + tbl
        elif par.startswith("**Figure "):
            _, caption = re.fullmatch(r"\*\*Figure ([\d.]+)\. (.*?)\*\*", par).groups()
        elif par.startswith("!["):
            path = re.search(r"\]\(\.\./([^)]+)\)", par)[1]
            width = "76%" if "task3_gscpi_goods" in path else "100%"
            yield f'#figure(image("/{path}", width: {width}), supplement: [Figure], caption: {prose(caption)})'
            caption = ""
        elif par.startswith("## "):
            number = re.match(r"## \d+\. (.+)", par)
            name = prose(number[1] if number else par[3:])
            func = "chapter" if number else "backmatter"
            yield f'#{func}({name}, {name})'
            if par == "## References":
                yield '#set par(first-line-indent: 0pt, hanging-indent: 2em)'
            elif par == "## Appendix":
                yield '#set par(first-line-indent: (amount: 2em, all: true), hanging-indent: 0pt)'
        elif par.startswith("### "):
            if par.startswith("### Appendix "):
                name = prose(par[4:])
                yield f'#bilingual-heading(2, {name}, {name}, numbered: false)'
            else:
                name = prose(re.sub(r"^### \d+\.\d+ ", "", par))
                yield f'#section({name}, {name})'
        elif par.startswith("<a name="):
            number, reference = re.fullmatch(r'<a name="ref-(\d+)"></a> (.+)', par).groups()
            yield f'#block({prose(reference)})#label("ref-{number}")'
        elif marker := LIST_MARKER.match(par):
            kind = "list" if marker[1] == "-" else "enum"
            items = ", ".join(prose(LIST_MARKER.sub("", line)) for line in par.splitlines())
            yield f'#{kind}(indent: 0pt, {items})'
        elif i + 1 < len(paragraphs) and LIST_MARKER.match(paragraphs[i + 1]):
            yield f'#block(sticky: true)[#set par(first-line-indent: 0pt); #({prose(par)})]'
        else:
            yield f'#({prose(par)})'


FRONT = '''
#cover(thesis)
#pagebreak()
#set page(numbering: "I", number-align: center + bottom)
#counter(page).update(1)
#page-title[Abstract]
{abstract}
#pagebreak()
#page-title[Table of Contents]
#english-outline()
#pagebreak()
#set page(numbering: "1", header: running-header())
#counter(page).update(1)
'''


def main():
    reports = ROOT / "reports"
    markdown = (reports / "final_report_en.md").read_text(encoding="utf-8")
    data = ROOT / "data/processed"
    timing = timing_table(pd.read_csv(data / "ar_arx_timing_metrics.csv"),
                          pd.read_csv(data / "ar_arx_timing_cw.csv"))
    if timing not in markdown:
        raise ValueError("Table 5.2 does not match the timing CSV files")
    header, body = markdown.split("\n## 1. ", 1)
    cover, abstract = header.split("\n## Abstract\n", 1)
    title, course, members = cover.strip().split("\n\n")
    info = (f'#let thesis = (title: {quote(title[2:])}, author: {quote(members.replace("**", ""))}, '
            f'cover-label: {quote(course.strip("*"))}, english-only: true)')
    layout = (ASSETS / "layout.typ").read_text(encoding="utf-8")
    chapters = "\n\n".join(content("## 1. " + body))
    source = "\n".join([info, layout, FRONT.format(abstract="\n\n".join(content(abstract))), chapters])
    args = ["typst", "compile", "--root", str(ROOT)]
    if WORD_FONTS.is_dir():
        args.extend(["--font-path", str(WORD_FONTS)])
    subprocess.run([*args, "-", str(reports / "final_report_en.pdf")],
                   input=source.encode("utf-8"), check=True)


if __name__ == "__main__":
    main()
