# Bericht als Quarto-Projekt

Der Jugend-forscht-Bericht liegt hier kapitelweise als `.qmd` vor. `report.qmd` fügt die Kapitel aus `chapters/` zusammen. Die Literatur steht in `references.bib` (BibTeX), Zitate haben die Form `[@schluessel]`.

```bash
quarto render report.qmd --to typst   # PDF ohne LaTeX
quarto render report.qmd --to pdf     # PDF mit LaTeX (einmalig: quarto install tinytex)
quarto render report.qmd --to docx    # Word
```

- **Schrift:** Arial, 11 pt, Ränder 2,5 cm, unten 2 cm. Unter Linux ohne Arial weicht Typst auf eine Ersatzschrift aus.
- **Zitierstil:** Autor-Jahr (Chicago, deutsche Lokalisierung). Für einen anderen Stil eine CSL-Datei unter `csl:` in `_quarto.yml` eintragen.
- **Abbildungen** liegen in `figures/` und werden mit `@fig-…` referenziert, Tabellen mit `@tbl-…`.

Die bei Jugend forscht eingereichte Fassung ist das Word-Dokument. Die Quarto-Fassung hat denselben Text, Seitenumbrüche und Layout weichen aber ab.
