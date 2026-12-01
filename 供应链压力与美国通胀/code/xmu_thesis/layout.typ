// Source: local 厦大毕业论文模板.typ, derived from 学位论文模板.docx.
// Retains the layout rules. The cover fields describe a course paper.

#let song = ("Times New Roman", "SimSun", "Songti SC")
#let hei = ("Arial", "SimHei", "Heiti SC")
#let kai = ("Times New Roman", "KaiTi", "Kaiti SC")
#let margins = (top: 30mm, bottom: 25.4mm, x: 31.7mm)

#set document(title: thesis.title, author: thesis.author, date: none)
#set text(font: song, size: 12pt, lang: if thesis.at("english-only", default: false) { "en" } else { "zh" }, region: if thesis.at("english-only", default: false) { "US" } else { "CN" })
#set page(paper: "a4", margin: margins)
#set par(justify: true, leading: 0.5em, spacing: 0.5em,
  first-line-indent: (amount: 2em, all: true))
#show par: set text(top-edge: 0.8em, bottom-edge: -0.2em)
#show list: set par(first-line-indent: 0pt)
#show enum: set par(first-line-indent: 0pt)

#let chinese-heading-number(..numbers) = {
  let ns = numbers.pos()
  if ns.len() == 1 {
    if thesis.at("english-only", default: false) { [Chapter #ns.first()#h(0.8em)] } else { [第#numbering("一", ns.first())章#h(0.8em)] }
  } else {
    [#numbering("1.1", ..ns)#h(0.6em)]
  }
}

#set heading(numbering: chinese-heading-number)
#show heading: it => {
  let style = (
    (size: 15pt, above: 24pt, below: 18pt, align: center),
    (size: 14pt, above: 18pt, below: 12pt, align: left),
    (size: 12pt, above: 12pt, below: 12pt, align: left),
  ).at(calc.min(it.level, 3) - 1)
  block(width: 100%, above: style.above, below: style.below, sticky: true)[
    #set par(justify: false, first-line-indent: 0pt)
    #align(style.align, text(font: hei, size: style.size, weight: "bold")[
      #if it.numbering != none {
        context (it.numbering)(..counter(heading).at(it.location()))
      }
      #it.body
    ])
  ]
}

#let bilingual-heading(level, cn, en, numbered: true) = heading(
  level: level,
  numbering: if numbered { chinese-heading-number } else { none },
  [#cn#metadata(en)<xmu-en>],
)
#let chapter(cn, en) = {
  pagebreak(weak: true)
  counter(figure.where(kind: image)).update(0)
  counter(figure.where(kind: table)).update(0)
  counter(math.equation).update(0)
  bilingual-heading(1, cn, en)
}
#let section(cn, en) = bilingual-heading(2, cn, en)
#let subsection(cn, en) = bilingual-heading(3, cn, en)
#let backmatter(cn, en) = {
  pagebreak(weak: true)
  bilingual-heading(1, cn, en, numbered: false)
}

#let page-title(body) = block(width: 100%, below: 24pt, sticky: true)[
  #set par(justify: false, first-line-indent: 0pt)
  #align(center, text(font: hei, size: 18pt, weight: "bold", body))
]

#let cover(info) = {
  set par(justify: false, first-line-indent: 0pt, leading: 0.6em)
  if not thesis.at("english-only", default: false) { v(18mm) }
  align(center)[
    #if thesis.at("english-only", default: false) {
      // The original emblem has white margins. Position the retained asset inside the brand area.
      block(width: 48mm, height: 28mm)[
        #place(center + horizon, image("/code/xmu_thesis/xmu-emblem.png", width: 47mm,
          alt: "Xiamen University emblem"))
      ]
      text(font: "Times New Roman", size: 16pt, weight: "bold",
        fill: rgb("#143468"))[Xiamen University]
    } else {
      image("/code/xmu_thesis/厦门大学校名.jpeg", width: 48mm)
    }
    #v(8mm)
    #text(size: 22pt, weight: "bold")[#info.cover-label]
    #v(14mm)
    #if thesis.at("english-only", default: false) { v(18pt * 1.6) }
    #if not thesis.at("english-only", default: false) {
      text(font: hei, size: 18pt, weight: "bold", info.title)
    }
    #v(4mm)
    #text(font: "Times New Roman", size: 16pt, weight: "bold",
      if thesis.at("english-only", default: false) { info.title } else { info.english-title })
    #v(13mm)
    #if thesis.at("english-only", default: false) {
      let (label, names) = info.author.split(": ")
      text(font: kai, size: 18pt)[#label:#linebreak()#text(size: 16pt, names)]
    } else {
      text(font: kai, size: 18pt, info.author)
    }
  ]
}

#let declaration(title, body, signature) = {
  page-title(title)
  text(size: 14pt, body)
  v(10mm)
  block(width: 100%)[
    #set par(justify: false, first-line-indent: 0pt)
    #align(right, text(size: 14pt, signature))
  ]
}

#let toc-row(title, page, level, dest) = block(
  width: 100%,
  above: if thesis.at("english-only", default: false) {
    if level == 1 { 20pt } else { 12pt }
  } else {
    if level == 1 { 6pt } else { 3pt }
  },
)[
  #set par(justify: false, first-line-indent: 0pt)
  #set text(size: if level == 1 { 14pt } else if thesis.at("english-only", default: false) { 11.5pt } else { 12pt })
  #pad(left: (level - 1) * 1.5em)[
    #link(dest, title)#h(0.45em)#box(width: 1fr, repeat(gap: 0.15em)[.])#h(0.45em)#link(dest, page)
  ]
]
#let english-outline() = context {
  let headings = query(heading.where(outlined: true))
  let titles = query(<xmu-en>)
  for (i, entry) in headings.enumerate() {
    if entry.level <= 3 {
      let dest = entry.location()
      let ns = counter(heading).at(dest)
      let prefix = if entry.numbering == none { [] }
        else if entry.level == 1 { [Chapter #ns.first()#h(0.6em)] }
        else { [#numbering("1.1", ..ns)#h(0.6em)] }
      let title = if thesis.at("english-only", default: false) {
        entry.body
      } else if i < titles.len() {
        titles.at(i).value
      } else {
        entry.body
      }
      toc-row(prefix + title, numbering("1", counter(page).at(dest).first()), entry.level, dest)
    }
  }
}

#let running-header() = context {
  let current = here().page()
  let candidates = query(heading.where(level: 1)).filter(h => h.location().page() <= current)
  let odd = calc.odd(counter(page).get().first())
  let title = if odd and candidates.len() > 0 {
    let h = candidates.last()
    let prefix = if h.numbering == none { [] }
      else { chinese-heading-number(..counter(heading).at(h.location())) }
    prefix + h.body
  } else { thesis.title }
  set par(justify: false, first-line-indent: 0pt)
  align(center, text(size: 10.5pt, title))
  v(2pt)
  line(length: 100%, stroke: 0.5pt)
}

#let chapter-number(n) = context {
  let ns = counter(heading).get()
  numbering("1.1", if ns.len() == 0 { 0 } else { ns.first() }, n)
}
#set figure(numbering: chapter-number)
#show figure.caption: set text(font: song, size: 10.5pt, weight: "bold")
#show figure.caption: set par(first-line-indent: 0pt, justify: false)
#show figure.where(kind: table): set figure.caption(position: top)
#set math.equation(numbering: n => [(#chapter-number(n))])
#show math.equation.where(block: true): set block(above: 9pt, below: 9pt)
#let three-line(columns, headers, ..cells) = {
  set text(size: 10.5pt)
  set par(first-line-indent: 0pt, justify: false)
  table(
    columns: columns,
    align: center + horizon,
    inset: (x: 7pt, y: 4pt),
    stroke: none,
    table.header(table.hline(stroke: 0.75pt), ..headers, table.hline(stroke: 0.5pt)),
    ..cells.pos(),
    table.hline(stroke: 0.75pt),
  )
}
