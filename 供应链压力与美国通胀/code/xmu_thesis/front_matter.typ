#cover(thesis)
#pagebreak()

#set page(numbering: thesis.roman, number-align: center + bottom)
#counter(page).update(1)

#page-title[摘　要]
#abstract-cn

#pagebreak()
#page-title[Abstract]
#block[
  #set text(lang: "en")
  #abstract-en
]

#pagebreak()
#page-title[目　录]
#block[
  #set par(first-line-indent: 0pt, justify: false)
  #show outline.entry: set text(size: 12pt)
  #show outline.entry.where(level: 1): set text(font: hei, size: 14pt, weight: "bold")
  #outline(title: none, depth: 3, indent: 1.5em)
]

#pagebreak()
#page-title[Table of Contents]
#english-outline()

#pagebreak()
#set page(numbering: "1", header: running-header())
#counter(page).update(1)
