# qultikz: build, test and check.  Run from the repository root.
#   make          build the demo and every test in tests/
#   make check    build, then run scripts/check.py (log + geometry checks) and check-errors
#   make check-errors  compile tests/errors/*.tex, each must fail with its expected message
#   make png      build, then render every page to build/png/ for visual review
#   make svg      rebuild the paper figures, then convert each to build/svg/<name>.svg (for the web)
#   make clean    remove build/ (and build-lualatex/, build-xelatex/)
#   make LATEX=lualatex check   (or xelatex) runs everything with another engine

LATEX    ?= pdflatex
LATEXOPT := -interaction=nonstopmode -halt-on-error -file-line-error
# each engine gets its own build directory, so `make LATEX=lualatex check` really rebuilds
BUILD    ?= $(if $(filter pdflatex,$(LATEX)),build,build-$(LATEX))
DPI      ?= 150
TESTS    := $(wildcard tests/*.tex)
TESTPDF  := $(patsubst tests/%.tex,$(BUILD)/tests/%.pdf,$(TESTS))
EXAMPLES := $(wildcard examples/*.tex)
EXPDF    := $(patsubst examples/%.tex,$(BUILD)/examples/%.pdf,$(EXAMPLES))
# figures for the paper draft: built in build/, the PDFs copied into paper_figs/ (committed)
PFIGS    := $(wildcard paper_figs/*.tex)
PFPDF    := $(patsubst paper_figs/%.tex,paper_figs/%.pdf,$(PFIGS))
PFPROTO  := $(patsubst %,paper_figs/s6_protocol_%.pdf,ccc_3r_913_ft ccc_3r_913_bare 3xx_3r_913_ft 3xx_3r_913_bare)
# notation.tex includes precompiled drawings, so it compiles without QuLtikz (Overleaf)
NOTSRC   := $(wildcard paper_figs/notation_src/*.tex)
NOTFIGS  := $(patsubst paper_figs/notation_src/%.tex,paper_figs/notation_figs/%.pdf,$(NOTSRC))
HIERSRC  := $(wildcard paper_figs/hiearchial/*.tex)
HIERPDF  := $(patsubst %.tex,%.pdf,$(HIERSRC))
DEMOPDF  := $(BUILD)/qultikz-demo.pdf
DOCPDF   := $(BUILD)/docs/qultikz-doc.pdf

.PHONY: all demo doc tests examples paper-figs svg check check-errors png readme-png clean

all: demo doc tests examples
examples: $(EXPDF)
paper-figs: $(NOTFIGS) $(PFPDF) $(PFPROTO) $(HIERPDF)
demo: $(DEMOPDF)
doc: $(DOCPDF)
tests: $(TESTPDF)

$(DEMOPDF): qultikz-demo.tex qultikz.sty | $(BUILD)
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD) $< > $(BUILD)/qultikz-demo.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/qultikz-demo.log | head -40; exit 1; }

# the manual is compiled twice for its table of contents
$(DOCPDF): docs/qultikz-doc.tex qultikz.sty | $(BUILD)/docs
	@echo "latex  $<"
	@for pass in 1 2; do $(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/docs $< > $(BUILD)/docs/qultikz-doc.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/docs/qultikz-doc.log | head -40; exit 1; }; done

$(BUILD)/examples/%.pdf: examples/%.tex qultikz.sty | $(BUILD)/examples
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/examples $< > $(BUILD)/examples/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/examples/$*.log | head -40; exit 1; }

# Every paper figure reads paper_figs/qultikz.cfg (white background; level colours until v1.0): the
# rules below put paper_figs/ on TEXINPUTS.  (The notation drawings stay monochrome.)
PFCFG    := paper_figs/qultikz.cfg
PFTEXIN  := TEXINPUTS=paper_figs:
# (a static pattern rule: only the top-level figures, not those in subfolders)
$(PFPDF): paper_figs/%.pdf: paper_figs/%.tex qultikz.sty $(PFCFG) | $(BUILD)/paper_figs
	@echo "latex  $<"
	@$(PFTEXIN) $(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/paper_figs $< > $(BUILD)/paper_figs/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/paper_figs/$*.log | head -40; exit 1; }
	@cp $(BUILD)/paper_figs/$*.pdf $@

# the examples' circuits, built again with the paper's settings
paper_figs/s6_protocol_%.pdf: examples/%.tex qultikz.sty $(PFCFG) | $(BUILD)/paper_figs
	@echo "latex  $< (paper settings)"
	@$(PFTEXIN) $(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/paper_figs -jobname=s6_protocol_$* $< \
	  > $(BUILD)/paper_figs/s6_protocol_$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/paper_figs/s6_protocol_$*.log | head -40; exit 1; }
	@cp $(BUILD)/paper_figs/s6_protocol_$*.pdf $@

paper_figs/notation_figs/%.pdf: paper_figs/notation_src/%.tex qultikz.sty | $(BUILD)/paper_figs/notation_src paper_figs/notation_figs
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/paper_figs/notation_src $< > $(BUILD)/paper_figs/notation_src/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/paper_figs/notation_src/$*.log | head -40; exit 1; }
	@cp $(BUILD)/paper_figs/notation_src/$*.pdf $@

paper_figs/notation.pdf: $(NOTFIGS)

paper_figs/hiearchial/%.pdf: paper_figs/hiearchial/%.tex qultikz.sty $(PFCFG) | $(BUILD)/paper_figs/hiearchial
	@echo "latex  $<"
	@$(PFTEXIN) $(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/paper_figs/hiearchial $< > $(BUILD)/paper_figs/hiearchial/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/paper_figs/hiearchial/$*.log | head -40; exit 1; }
	@cp $(BUILD)/paper_figs/hiearchial/$*.pdf $@

# tests/cfg.tex reads its own qultikz.cfg; no other test sees one
$(BUILD)/tests/cfg.pdf: TEXIN := tests/cfg:
$(BUILD)/tests/cfg.pdf: tests/cfg/qultikz.cfg
$(BUILD)/tests/%.pdf: tests/%.tex qultikz.sty qecgadgets.sty | $(BUILD)/tests
	@echo "latex  $<"
	@$(if $(TEXIN),TEXINPUTS=$(TEXIN)) $(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/tests $< > $(BUILD)/tests/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/tests/$*.log | head -40; exit 1; }

check: all
	@python3 scripts/check.py $(BUILD)
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

check-errors:
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

png: all | $(BUILD)/png
	@for f in $(DEMOPDF) $(DOCPDF) $(TESTPDF) $(EXPDF); do \
	  pdftoppm -r $(DPI) -png $$f $(BUILD)/png/$$(basename $$f .pdf); done
	@ls $(BUILD)/png

# SVG for documentation sites: every paper figure (not notation.pdf, a document), glyphs
# outlined by pdftocairo so the SVGs need no fonts; the white page (qultikz.cfg) comes along
SVGPDF   := $(filter-out paper_figs/notation.pdf,$(PFPDF)) $(PFPROTO) $(HIERPDF)
svg: paper-figs | $(BUILD)/svg
	@for f in $(SVGPDF); do pdftocairo -svg $$f $(BUILD)/svg/$$(basename $$f .pdf).svg || exit 1; done
	@echo "$(words $(SVGPDF)) SVGs in $(BUILD)/svg/"

# docs/*.png: committed renders of the reference sheet for README.md
readme-png: $(DEMOPDF) $(EXPDF)
	@python3 scripts/readme_png.py $(DEMOPDF) 1:docs/reference-sheet.png 2:docs/network-gadgets.png \
	  12:docs/examples.png
	@python3 scripts/readme_png.py $(BUILD)/examples/composition_3r.pdf 1:docs/composition-3r.png
	@python3 scripts/readme_png.py $(BUILD)/examples/ccc_3r_913_bare.pdf 1:docs/ccc-3r-913-bare.png

$(BUILD) $(BUILD)/tests $(BUILD)/png $(BUILD)/svg $(BUILD)/docs $(BUILD)/examples $(BUILD)/paper_figs \
  $(BUILD)/paper_figs/notation_src paper_figs/notation_figs $(BUILD)/paper_figs/hiearchial:
	@mkdir -p $@

clean:
	rm -rf build build-lualatex build-xelatex
