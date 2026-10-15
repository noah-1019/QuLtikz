# Kickoff prompt for Claude Code

Open a terminal in this folder, run `claude`, and paste everything below the line.
Afterwards, for later sessions, a one-liner is enough (CLAUDE.md is loaded automatically):
"Continue with the next ROADMAP item."

---

You're taking over development of `qecgadgets`, a LaTeX package on top of quantikz for
drawing QEC and quantum-network protocols at the gadget level. CLAUDE.md describes the
convention, the public API, the workflow and the open questions; ROADMAP.md lists the
work in priority order; `.claude/rules/tex-internals.md` explains how the package hooks
into quantikz and the TeX pitfalls already found.

Start like this:

1. Read CLAUDE.md, ROADMAP.md and `.claude/rules/tex-internals.md`, then read
   `qecgadgets.sty` in full.
2. Check the toolchain: `pdflatex --version`, `kpsewhich quantikz.sty`, `pdftoppm -v`,
   `python3 -c "import pymupdf"`. Tell me about anything missing and how to install it on
   my machine; don't work around a missing tool by skipping checks.
3. If this folder is not a git repository yet, `git init` and commit the current state as
   "Import qecgadgets v0.2".
4. Run `make check` and `make png`. Look at `build/png/qecgadgets-demo-1.png`,
   `qecgadgets-demo-2.png` and `gadgets-1.png`, and tell me in a few lines whether
   anything renders differently from what CLAUDE.md describes on this machine.
5. Ask me the three open questions from CLAUDE.md in one message, and record my answers
   in CLAUDE.md.
6. Then work through ROADMAP.md from the top, skipping items whose NEEDS-NOAH question I
   haven't answered. For each item: write or extend a test first, implement, `make check`
   (0 failures, 0 warnings), `make png` and inspect the images you affected, update the
   reference sheet / CHANGELOG / version when the API or appearance changes, then commit.
   After each item, stop and show me the check output and the relevant PNG before moving
   on.

Ground rules: keep the public API backward compatible unless I agree to a break; never
draw gadgets as free-standing TikZ; never edit quantikz itself; when a render looks
wrong, find the cause in the PDF geometry (PyMuPDF) before changing code.
