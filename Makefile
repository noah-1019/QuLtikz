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

.PHONY: all demo tests check check-errors png clean

all: demo tests
demo: $(DEMOPDF)
tests: $(TESTPDF)

$(DEMOPDF): qultikz-demo.tex qultikz.sty | $(BUILD)
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD) $< > $(BUILD)/qultikz-demo.out \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/qultikz-demo.log | head -40; exit 1; }

$(BUILD)/tests/%.pdf: tests/%.tex qultikz.sty qecgadgets.sty | $(BUILD)/tests
	@echo "latex  $<"
	@$(LATEX) $(LATEXOPT) -output-directory=$(BUILD)/tests $< > $(BUILD)/tests/$*.out \
	  || { grep -A6 -E "^(!|.*\.tex:[0-9]+:)" $(BUILD)/tests/$*.log | head -40; exit 1; }

check: all
	@python3 scripts/check.py $(BUILD)
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

check-errors:
	@LATEX=$(LATEX) python3 scripts/check_errors.py $(BUILD)

png: all | $(BUILD)/png
	@for f in $(DEMOPDF) $(TESTPDF); do \
	  pdftoppm -r $(DPI) -png $$f $(BUILD)/png/$$(basename $$f .pdf); done
	@ls $(BUILD)/png

$(BUILD) $(BUILD)/tests $(BUILD)/png:
	@mkdir -p $@

clean:
	rm -rf build build-lualatex build-xelatex
