"""Render the course paper with the local Xiamen University Typst thesis template."""
from itertools import takewhile
from pathlib import Path
import re

from task3_report import inline, quote

ASSETS = Path(__file__).with_name("xmu_thesis")
WORD_FONTS = Path("/Applications/Microsoft Word.app/Contents/Resources/DFonts")
EN_HEADINGS = {
    "引言": "Introduction",
    "经济背景与研究问题": "Background and Research Question",
    "指标与相关研究": "Index and Related Literature",
    "比较设计与主要发现": "Design and Main Findings",
    "数据与描述性分析": "Data and Descriptive Analysis",
    "来源、单位和覆盖": "Data Sources, Units and Coverage",
    "分布与时间动态": "Distribution and Time Dynamics",
    "平稳性诊断与变量口径": "Stationarity and Variable Definition",
    "预测方法": "Forecasting Methodology",
    "预测对象与嵌套模型": "Target and Nested Models",
    "共同样本和初始选阶": "Common Sample and Lag Selection",
    "扩展窗口与日历约束": "Expanding Window and Calendar Constraints",
    "误差与 Clark–West 检验": "Forecast Loss and the Clark–West Test",
    "实证结果": "Empirical Results",
    "主规格的样本外误差": "Out-of-Sample Forecast Errors",
    "嵌套检验": "Nested Forecast Comparison",
    "疫情前后误差的描述性比较": "Forecast Errors Before and Since 2020",
    "稳健性分析": "Robustness Analysis",
    "将供应链压力水平换为一阶差分": "First-Differenced Supply Chain Pressure",
    "固定长度滚动窗口": "Fixed-Length Rolling Window",
    "结论": "Conclusion",
    "参考文献": "References",
    "附录　成员分工、AI 使用与复现材料": "Appendix",
    "成员分工": "Team Contributions",
    "AI 使用记录": "AI Usage Log",
    "领先相关诊断": "Lead Correlations",
    "复现材料": "Reproduction Materials",
}
OBJECT_NUMBER = {
    "表": dict(zip(("1", "2", "3", "4", "5", "6", "7", "A1"),
                  ("2.1", "2.2", "3.1", "4.1", "4.2", "4.3", "5.1", "A.1"))),
    "图": {"1": "2.1", "2": "4.1", "3": "4.2"},
}
CITE = re.compile(r"\[\[([a-z0-9-]+)\]\]")
REFERENCE = re.compile(r"^@ref ([a-z0-9-]+) ([^\n]+)\n?", re.M)
MATH_NUMBER = dict(zip("12345678", ("2.1", "3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "5.1")))


def renumber(text):
    text = re.sub(r"([图表]) ?(A1|[1-7])(?![\d.])",
                  lambda m: f"{m[1]} {OBJECT_NUMBER[m[1]].get(m[2], m[2])}", text)
    return re.sub(r"式（([1-8])）", lambda m: f"式（{MATH_NUMBER[m[1]]}）", text)


def paragraphs(text):
    return "\n\n".join(f"#({inline(line)})" for line in text.splitlines() if line.strip())


def front_data(title, subtitle, abstract_cn, abstract_en):
    info = {
        "title": title, "english-title": subtitle, "author": "小组成员：【待填写】",
        "cover-label": "时 间 序 列 分 析 课 程 论 文", "roman": "I",
    }
    literals = ",\n".join(f"  {key}: {quote(value)}" for key, value in info.items())
    return (f"#let thesis = (\n{literals},\n)\n"
            f"#let abstract-cn = [\n{paragraphs(abstract_cn)}\n]\n"
            f"#let abstract-en = [\n{paragraphs(abstract_en)}\n]\n")


def table_source(lines, title, appendix):
    rows = [[c.strip() for c in row.strip("|").split("|")] for row in lines]
    headings = ", ".join(inline(c) for c in rows[0])
    cells = ", ".join(inline(c) for row in rows[2:] for c in row)
    # Keep the template's table font and padding while giving wordier columns more width.
    widths = {
        "时期": (.85, 1.55, .65, .9, .9, .9, .9, 1.25),
        "序列": (1.7, .7, 1, 1.1, 1, 1),
        "规格": (.55, 1.25, .55, 1.15, 1.2, 1.15, 1.12, 1.03),
    }
    key = rows[0][1] if rows[0][1] == "规格" else rows[0][0]
    cols = ", ".join(f"{weight}fr" for weight in widths.get(key, (1,) * len(rows[0])))
    appendix_number = ', numbering: n => "A." + str(n)' if appendix else ""
    return (f'#figure(three-line(({cols}), ({headings}), {cells}), kind: table, '
            f'supplement: [表], caption: {inline(title)}{appendix_number})')


def citations(body):
    entries = REFERENCE.findall(body)
    texts = dict(entries)
    keys = list(dict.fromkeys(CITE.findall(body)))
    if len(texts) != len(entries) or set(keys) != set(texts):
        raise ValueError("Each bibliography entry needs a unique key and a text citation")
    return {key: (i, texts[key]) for i, key in enumerate(keys, 1)}


def citing_inline(line, references):
    parts = []
    cursor = 0
    for match in CITE.finditer(line):
        if cursor < match.start():
            parts.append(inline(line[cursor:match.start()]))
        key = match[1]
        number = references[key][0]
        parts.append(f'link(label("ref-{key}"), super(text("[{number}]")))')
        cursor = match.end()
    if cursor < len(line):
        parts.append(inline(line[cursor:]))
    return " + ".join(parts) or "[]"


def markdown_references(body, references):
    def cite(match):
        key = match[1]
        return f'<sup><a href="#ref-{key}">[{references[key][0]}]</a></sup>'

    body = CITE.sub(cite, body)
    items = "\n\n".join(
        f'<a name="ref-{key}"></a> [{number}] {content}'
        for key, (number, content) in references.items()
    )
    return body.replace("@@BIBLIOGRAPHY@@", items)



def body_source(body, formulas, references):
    out = []
    appendix = False
    source = iter(body.splitlines())
    for line in source:
        if not line:
            continue
        if line.startswith("## "):
            numbered = re.match(r"## \d+　(.+)", line)
            name = numbered[1] if numbered else line[3:]
            appendix = name.startswith("附录")
            method = "chapter" if numbered else "backmatter"
            out.append(f"#{method}([{name}], [{EN_HEADINGS[name]}])")
            if name == "参考文献":
                out.append("#set par(first-line-indent: 0pt, hanging-indent: 2em)")
            elif appendix:
                out.append("#set par(first-line-indent: (amount: 2em, all: true), hanging-indent: 0pt)")
        elif line.startswith("### "):
            prefix, name = line[4:].split(" ", 1)
            if appendix:
                out.append(f'#bilingual-heading(2, [{prefix} {name}], [{prefix} {EN_HEADINGS[name]}], numbered: false)')
            else:
                out.append(f"#section([{name}], [{EN_HEADINGS[name]}])")
        elif line.startswith("**表 "):
            _, title = line.strip("*").split("　", 1)
            next(source)
            rows = list(takewhile(lambda s: s.startswith("| "), source))
            out.append(table_source(rows, title, appendix))
        elif line.startswith("!["):
            title, path = re.fullmatch(r"!\[图 [^　]+　([^]]+)\]\(\.\./([^)]+)\)", line).groups()
            note = next(source).removeprefix("> ")
            width = "76%" if path.endswith("task3_gscpi_goods.png") else "100%"
            out.append(f'#figure(image("/{path}", width: {width}), kind: image, '
                       f'supplement: [图], caption: {inline(title)})')
            out.append(f'#block[#set par(first-line-indent: 0pt); #text(size: 9pt, {inline("注：" + note)})]')
        elif line == "@@BIBLIOGRAPHY@@":
            for key, (number, content) in references.items():
                out.append(f'#block({inline(f"[{number}] {content}")})#label("ref-{key}")')
        elif line.startswith("@@MATH:"):
            out.append(f"$ {formulas[line[7:-2]][0]} $")
        else:
            out.append(f"#({citing_inline(line, references)})")
    return "\n\n".join(out)


def render(template, formulas, abstract_en):
    header, _, rest = template.partition("## 摘要\n")
    abstract_cn, _, body = rest.partition("## 1　引言")
    title, subtitle, *_ = [line.lstrip("# ") for line in header.splitlines() if line.strip()]
    body = renumber("## 1　引言" + body)
    references = citations(body)
    body = REFERENCE.sub("", body).replace("@@REFERENCE_LIST@@", "@@BIBLIOGRAPHY@@")
    source = "\n".join([
        front_data(title, subtitle, abstract_cn, abstract_en),
        (ASSETS / "layout.typ").read_text(encoding="utf-8"),
        (ASSETS / "front_matter.typ").read_text(encoding="utf-8"),
        body_source(body, formulas, references),
    ])
    return source, markdown_references(body, references)
