# QuLtikz

QuLtikz (`qultikz.sty`, formerly `qecgadgets`) is a LaTeX package, layered on quantikz, for drawing quantum error correction and
quantum-network protocols at the *gadget* level. Owner: Noah (QEC / quantum networking
researcher; also maintains a Julia simulation framework for teleportation-based EC
protocols that will eventually emit these figures).

The convention, which every change must preserve:

1. **Gadget kind = shape.** Sources are a box with an output fan, encoders add an input
   funnel, syndrome extraction is a trapezoid, decoders are a trapezoid with a doubled
   wide edge, the entanglement swap is a tall box with circled ports. Teleportation EC
   is a hexagon with circled ports, logical measurement a D, and distillation narrows
   from inputs to outputs. Code conversion is a parallelogram and transmission an arrow.
   A network site is a translucent region behind the circuit, not a gadget.
2. **Implementation = the text on the shape** (name, validation, type, rounds).
3. **Encoding level = the wire.** `\lvl{R}` marks a wire's level; any level other than 0
   is a logical wire and is drawn thick. Gadgets never carry the level themselves.

## Files

- `qultikz.sty` – the package (single file). Load with `\usepackage{qultikz}`.
- `qultikz.cfg` (optional, not in the root) – read at the end of the package if TeX finds one;
  `paper_figs/qultikz.cfg` holds the paper's shared settings (the Makefile puts `paper_figs/` on
  `TEXINPUTS` for those figures). `tests/cfg/qultikz.cfg` is for `tests/cfg.tex` only.
- `qecgadgets.sty` – compatibility shim for the old name; only `\RequirePackage{qultikz}`.
  Never add code to it. Macro names (`\qecset`, `qec ...` keys, `\q...` gadgets) and
  the internal `\qec@` prefix deliberately kept the old prefix: renaming them would break
  documents.
- `qultikz-demo.tex` – reference sheet: the convention, an options page (every node and
  `\qecset` key with its default) and two worked examples. Keep it in sync with the API.
- `docs/qultikz-doc.tex` – the manual (every macro and key, convention, errors, pitfalls).
  Its examples are written once in `example` environments (shown verbatim and typeset).
  Keep it in sync with the API too; built by `make` into `build/docs/`.
- `docs/*.png` – committed renders of the reference sheet for README.md (`make readme-png`).
- `examples/*.tex` – CCC and 3XX on 3R (913, FT and bare) and their composition diagrams;
  built by `make`, structure checked by `check.py` (`check_protocol`).
- `paper_figs/` – figures for the paper draft, one per section (`README.md` maps them);
  `make paper-figs` rebuilds the PDFs in place. Keep them in step with the draft.
  `paper_figs/notation.tex` includes its drawings as precompiled PDFs (`notation_figs/`, built
  from `notation_src/`) so it compiles without QuLtikz on Overleaf. To change a drawing, edit
  its source in `notation_src/`, never the `.tex` (check.py fails if it loads QuLtikz).
- `tests/*.tex` – regression and smoke tests (`standalone` class). Each file's header says
  what `scripts/check.py` asserts about it.
- `tests/errors/*.tex` – expected-failure tests; the `% expect:` header holds the
  message the first error must contain. Add one for every new `\PackageError`.
- `scripts/check.py` – log checks + geometry checks on the built PDFs (PyMuPDF).
- `scripts/check_errors.py` – runs the expected-failure tests (`make check-errors`).
- `Makefile` – the only build entry point.
- `ROADMAP.md` – prioritised work with acceptance criteria. `CHANGELOG.md` – history.
- `GLYPHS.md` – the accepted glyph proposals (decision 6), mock-ups in `docs/glyph-proposal.tex`
  (built by hand, not by `make`).
- `.claude/rules/tex-internals.md` – how the package hooks into quantikz and the TeX
  pitfalls already hit. It loads automatically when you edit the `.sty` or tests;
  read it before changing anything non-trivial.

## Commands

```sh
make            # build demo + every test into build/
make check      # build, scripts/check.py, then check-errors; both must report 0 failure(s)
make check-errors  # tests/errors/*.tex must each FAIL with their `% expect:` message
make png        # render every page to build/png/ (DPI=150 by default; make png DPI=300)
make paper-figs  # rebuild paper_figs/*.pdf (the paper draft's figures)
make svg        # paper figures as SVG in build/svg/ (pdftocairo)
make LATEX=lualatex check   # same with LuaLaTeX (build-lualatex/); also LATEX=xelatex
make clean
```

All three engines must pass `make check`. Don't compare text-span heights in `check.py`:
PyMuPDF's span boxes come from font metrics, and those differ between engines.

Requirements: TeX Live with quantikz >= 1.0 (developed against quantikz 1.0.1,
2023/05/24, pdfTeX 1.40.25), GNU make, poppler's `pdftoppm` and `pdftocairo`, Python 3 with
`pip install pymupdf`. Without PyMuPDF the geometry checks are skipped with a warning;
install it rather than accept the skip.

## Workflow for every change

1. Read the relevant part of `qultikz.sty` and the internals rule file first.
2. Add or extend a test in `tests/` that exercises the change. If the property can be
   measured (positions, line widths, containment, presence/absence of wires), add an
   assertion to `scripts/check.py` and describe it in the test's header comment.
3. `make check` must pass with 0 failures and 0 warnings.
4. `make png`, then **look at** the PNG of every figure you touched (Read the image).
   For detail, crop at high resolution:
   `pdftoppm -r 300 -png -f 1 -l 1 -x X -y Y -W W -H H build/tests/foo.pdf /tmp/crop`.
   Low-resolution rasters make some 0.8pt wires look thicker than others; judge line
   widths from `check.py`/PyMuPDF numbers, not from the picture.
5. If the public API or appearance changed, update the reference sheet in
   `qultikz-demo.tex`, add a `CHANGELOG.md` entry, and bump the version in
   `\ProvidesPackage` (minor for new features, patch for fixes).
6. Report back with: what changed, the check output, and the PNG(s) you inspected.

When something looks wrong in a render, find the cause in the PDF geometry before
changing code (PyMuPDF `page.get_drawings()` gives every path, width and fill).

## Public API (keep backward compatible unless Noah agrees to a break)

All gadget macros are expandable and must be the first thing in a quantikz cell, like
`\gate`. `[opts]` is passed to the gadget's TikZ node.

| Macro | Meaning |
| --- | --- |
| `\qsource[opts]{wires}{name}{validation}{type}` | ancilla / cat / entanglement source |
| `\qencode[opts]{wires}{name}{rounds}` | encoder, level R-1 in, level R out |
| `\qsynd[opts]{wires}{Pauli string}{type}` | syndrome extraction |
| `\qdecode[opts]{wires}{type}{r}` | decoder (`r` may be empty) |
| `\qswap[opts]{name}{A}{A_m}{B_m}{B}` | entanglement swap on 4 consecutive wires; memory rows stop |
| `\qlgate[opts]{P_i}{R}` | logical single-qubit gate, label `P_i^{(R)}` |
| `\qctrl[opts]{k}` | control side of a logical multi-qubit gate, target k rows away (k<0: above) |
| `\qmeasure[opts]{wires}{basis}{type}` | logical measurement (D); rows turn classical after it |
| `\qdistill[opts]{in}{out}{name}{rounds}` | entanglement distillation; the top `out` rows go on (bottom with `qec flip`), the rest stop |
| `\qconvert[opts]{wires}{from}{to}` | code conversion / switching (parallelogram) |
| `\qtele[opts]{name}{D}{A}{B}` | teleportation-based EC on 3 rows; D and A stop, data leaves on B |
| `\qtransmit[opts]{wires}{dest}` | transmission to another location (arrow, "to dest") |
| `\qsite[opts]{wires}{steps}{name}` | translucent network-site region behind the circuit (not a gadget; may share a cell) |
| `\qrswap[opts]{name}{L}{R}` | swap at a repeater, on its two registers only (any level of the tree); both rows stop |
| `\qchannel[opts]{label}` | noisy channel: wavy stretch of wire in its own cell; label in math mode |
| `\qnode[opts]{rows}{name}` | translucent band over a node's registers to the last column (first cell of the row) |
| `\qcomposite[opts]{wires}{name}{detail}` | composite gadget: one rounded, doubled box for a sub-circuit drawn elsewhere (closed form of `\qexpand`) |
| `\qchain[opts]{n_R}{placement}{codes}` | protocol composition diagram (TQE paper Fig. 16), a TikZ picture, not a circuit; `rounds=box`, `swaps`, `order=sequential`, `level labels`, `round sep` |
| `\qexpand[gategroup opts]{name}` | zoom-in frame: `\gategroup` in the house style (dashed, rounded, name below) |
| `\lvl[opts]{R}` | level marker, alone in a cell; sets the row to physical (R=0) or logical |
| `\qport{A}`, `\qportout{A}` | legacy manual port circles (still supported) |
| `\setwiretype{l}` | logical wire without a marker (quantikz's own q/c/b/n still work) |

Node keys for `[opts]`: `qec flip` (output side on top), `qec out={label}` (classical
stub label; `{}` removes it), `qec stub length=<dim>` (this gadget's stub), `qec level out=R` (the gadget's rows switch
to level R's wire type after its column; `\qsource/\qencode/\qsynd/\qdecode` only),
`qec ports out` / `qec ports out={A'}{B'}` (`\qswap`: output circles on rows A and B;
`\qtele`: on row B), `qec site color=<colour>` and `qec site label=below` (`\qsite`),
`qec node label=inside` (`\qnode`), `qec to=k` (`\qencode`/`\qsynd`: syndromes as a classical
wire to the decoder k rows away, same column), `qec count=N` (`\lvl`), plus any TikZ key. Global settings: `\qecset{...}` with
`fan width`, `funnel width`, `overhang`, `decoder overhang`, `stub length`, `port room`,
`port size`, `logical wire width`, `name font`, `field font`, `note font`, `level format`,
`symbolic level format` (`#1`: `\lvl{R-1}` reads `R-1`), `rounds format` (`r{=}#1`, numeric r only),
`level colors` (off by default; `{0=black,1=blue!70!black}` tints wires by level),
`stub background` (none), `compact` (drops fields, notes, counts), `background` (none; page fill), `measure bulge`, `teleport point`, `arrow head`,
`arrow head width`, `site color`, `site opacity`, `site padding`, `site font`, `node color`,
`channel width`, `count format`, `composite radius`, `composite gap`.

## Design rules

- Every gadget is a quantikz `\gate` whose node shape is replaced by a custom pgf shape
  that inherits the rectangle's anchors and border. Never draw a gadget as free-standing
  TikZ on top of the circuit: you lose wire attachment, multi-wire spans and
  `\gategroup`/`\wire` compatibility.
- A new shape must **contain the node rectangle**: wires end on that rectangle and are
  hidden by the white fill. Anything that must reach further (trapezoid overhang) is
  drawn outside it; anything wires must attach to (fan base, funnel base) is its edge.
- Keep macro arguments plain positional text so code generators (the Julia side) can
  emit them without escaping tricks.
- Do not make the package depend on a font encoding or extra packages beyond tikz,
  quantikz, graphicx, etoolbox (and expl3, which the kernel provides).
- Prefer adding `\qecset` keys over hard-coding new dimensions.
- Do not change quantikz itself; hooks live in the `.sty` behind `\ifdefined` guards
  that warn and degrade gracefully.

## Design decisions (answered by Noah, 2026-10-14)

1. **A level-R wire is one code block**, not one logical qubit: it may carry k >= 1
   logical qubits. The package does not validate wire counts across encoders, and a
   zoomed-in view maps one level-R wire to the n wires of its block (braced group).
2. **The decoder keeps the level.** It consumes the syndrome set and its wire stays at level
   R; `r` is the number of syndrome rounds it decodes.
3. **Multi-qubit gate:** the trapezoid (`\qctrl`) is the control side and the P box the
   target. The X in the hand-drawn encoder fan has no meaning, so there is no crossed-fan
   option.

4. **Repeater protocols** (2026-10-14):
   - The composition diagram (`\qchain`) follows the TQE paper's Fig. 16. Every level of the
     swap tree gets a dotted bracket (X levels stay blank), and rounds are labelled `C_i` by
     default, with the codes optional (`labels=codes`).
   - Circuits are hand-laid with the parts `\qrswap`, `qec to`, `\qchannel`, `\qnode` and
     `qec count`. There is no generator for now.
   - Circuits are drawn with 913 in every round, FT and bare.
   - Convention used in those circuits: in a round, the receiver's block is at level R once
     the sender encodes, so its `\lvl{R}` comes before its decoder (the decoder keeps the
     level, decision 2).
   - The FT end decode (TeleportDecoder) is drawn as `\qdecode{1}{teleport}{}` followed by
     `\lvl{0}`. It is the one decoder that lowers the level; Noah may want its own glyph.

5. **Building figures up from circuits** (2026-11-05): Noah asked for a composite glyph and a tree
   layout in the package, to show protocols at zoom levels (circuit, gadget, round, network).
   - The composite gadget is a rounded box with a doubled outline: the closed form of a
     `\qexpand` frame, so "dashed rounded = opened, doubled rounded = closed". It is a new
     gadget kind (a stand-in for any sub-circuit), so it carries no level and no stub.
   - The tree layout is `\qchain` with `rounds=box` and `swaps`. `order=sequential` follows the
     package's P34: a link that joins later is distilled on its own through every code the
     span has had, drawn in that code's row under the link.

New open questions go here; ask Noah before work that depends on them.

6. **Glyphs for the AdaptiveDistillation.jl gadgets** (2026-11-25): Noah accepted the proposals in
   `GLYPHS.md` (mock-ups: `docs/glyph-proposal.tex`, `docs/glyph-proposal-*.png`).
   - `TeleportDecoder` is `\qtdecode{wires}{name}{r}`, the `\qtele` hexagon on one row. It keeps
     the level, so the `\lvl{0}` after the end decode goes and decision 2 has no exception.
   - `Perfect(g)` is hatching: the node key `qec ideal` for one gadget, `\qideal{wires}{steps}{label}`
     (a hatched band like `\qsite`) for a span. The ideal readout is `\qtdecode[qec ideal]`.
   - `Evaluate` is `\qevaluate{k}{label}`: diamonds on the two rows joined by a dotted line;
     wires pass through.
   - `LogicalPostselect` is `\qpostselect{wires}{type}{r}`: extraction trapezoid, `herald` stub.
   - `ChannelSource` is `\qsource` + `\qchannel` on Bob's row, and `LocalDecoder` is
     `\qdecode{1}{local}{r}`: no new glyphs.
   - Swaps keep the tall box. The text names the implementation (`transversal`, `logical`; `BSM`
     only when none is chosen), ports only where the figure names the rows, no stub in circuits.
   - No per-level split helper: `s2_zoom_levels` is the pattern.
   Until `\qtdecode` exists (ROADMAP item 16), the figures keep `\qdecode{1}{teleport}{}` + `\lvl{0}`.

See `ROADMAP.md` for what to work on next.
