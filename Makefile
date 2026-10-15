# qultikz: build, test and check.  Run from the repository root.
#   make          build the demo and every test in tests/
#   make check    build, then run scripts/check.py (log + geometry checks) and check-errors
#   make check-errors  compile tests/errors/*.tex, each must fail with its expected message
#   make png      build, then render every page to build/png/ for visual review
#   make clean    remove build/ (and build-lualatex/, build-xelatex/)
#   make LATEX=lualatex check   (or xelatex) runs everything with another engine

LATEX    ?= pdflatex
LATEXOPT := -interaction=nonstopmode -halt-on-error -file-line-error
# each engine gets its own build directory, so `make LATEX=lualatex check` really rebuilds
BUILD    ?= $(if $(filter pdflatex,$(LATEX)),build,build-$(LATEX))
DPI      ?= 150
TESTS    := $(wildcard tests/*.tex)
TESTPDF  := $(patsubst tests/%.tex,$(BUILD)/tests/%.pdf,$(TESTS))
DEMOPDF  := $(BUILD)/qultikz-demo.pdf
DOCPDF   := $(BUILD)/docs/qultikz-doc.pdf

.PHONY: all demo doc tests check check-errors png readme-png clean

all: demo doc tests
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

$(BUILD)/tests/%.pdf: tests/%.tex qultikz.sty qecgadgets.sty | $(BUILD)/tests
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/tests $< > $(BUILD)/tests/$*.stdout \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/tests/$*.log | head -40; exit 1; }

check: all
	@python3 scripts/check.py $(BUILD)
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

check-errors:
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

png: all | $(BUILD)/png
	@for f in $(DEMOPDF) $(DOCPDF) $(TESTPDF); do \
	  pdftoppm -r $(DPI) -png $$f $(BUILD)/png/$$(basename $$f .pdf); done
	@ls $(BUILD)/png

# docs/*.png: committed renders of the reference sheet for README.md
readme-png: $(DEMOPDF)
	pdftoppm -r 110 -png -f 1 -l 1 -singlefile $(DEMOPDF) docs/reference-sheet
	pdftoppm -r 110 -png -f 3 -l 3 -singlefile $(DEMOPDF) docs/examples

$(BUILD) $(BUILD)/tests $(BUILD)/png $(BUILD)/docs:
	@mkdir -p $@

clean:
	rm -rf build build-lualatex build-xelatex
