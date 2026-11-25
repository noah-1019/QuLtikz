# Changelog

## Unreleased

- `GLYPHS.md`: the accepted glyphs for the AdaptiveDistillation.jl gadgets (IMPROVEMENTS.md items
  2, 4, 12), with mock-ups (`docs/glyph-proposal.tex`, `docs/glyph-proposal-*.png`). Not
  implemented yet (ROADMAP item 16).
- Swap text names the implementation: `s3f_entanglement_swap` reads `logical` / `transversal`
  (was `logical BSM` / `transversal BSM`), `s2_zoom_levels` reads `BSM` (was `swap`).

## v0.13 (2026-11-25)

From `IMPROVEMENTS.md` (found while using the figures in the AdaptiveDistillation.jl docs):

- Symbolic levels and rounds print as written: `\lvl{R}` reads `R` and `\lvl{R-1}` reads
  `R−1` (was `R=R`, `R=R−1`); `\qdecode{1}{lookup}{r}` notes `r` (was `r=r`). Numbers are
  unchanged (`R=1`, `r=3`). New `\qecset` keys `symbolic level format` (`#1`) and
  `rounds format` (`r{=}#1`).
- `\qecset{compact}`: drops field lines, corner notes, block counts and composite detail
  lines, for circuits shown below print width; `compact=false` restores them.
- `\qecset{background=white}`: fills the page behind the figure (the whole page of a
  standalone figure), so exports stay legible on dark pages. Drawn as a page-sized rule in
  the `shipout/background` hook, the same on all three engines (xdvipdfmx drops a white
  `\pagecolor`).
- `qultikz.cfg`: read at the end of the package if TeX finds one, for settings shared by a set
  of figures. `paper_figs/qultikz.cfg` now holds the paper's level colours and white page;
  the figures no longer set them one by one, and the `s6_protocol_*` copies of the examples
  are built with it (they were uncoloured).
- `make svg`: every paper figure as SVG in `build/svg/` (pdftocairo, glyphs outlined).
- Figures: the verified cat (`s3b`) checks `Z_1 Z_i`, one verifier per pair `(1, i)`, as
  AdaptiveDistillation.jl simulates it (was neighbouring pairs); `s3c` draws the Shor-style
  extraction's circuit; in the 3R protocol circuits the level-2 and level-3 decoders read
  `outer` (was `logical`, which also names the bare swaps).
- Tests: `tests/compact.tex`, `tests/background.tex`, `tests/cfg.tex` (with its own
  `tests/cfg/qultikz.cfg`); `check.py` also checks that the protocol circuits' decoders never
  read `logical`. The composite check compares text centres, not span heights (it failed with
  LuaLaTeX).
- README links the `paper_figs/` gallery.

## v0.12 (2026-11-05)

Building protocol figures up from circuits (asked for by Noah, 2026-11-05):

- `\qcomposite[opts]{wires}{name}{detail}`: the composite gadget, one box for a whole
  sub-circuit drawn elsewhere (a round of distillation on a link). A rounded box with a doubled
  outline, the closed form of the dashed `\qexpand` frame; name and detail centred; no stub
  unless `qec out`. New `\qecset` keys `composite radius` (3pt) and `composite gap` (1.2pt).
- `\qchain` options:
  - `rounds=box`: every round drawn as a small composite box (style `qec chain box`);
  - `swaps`: a crossed disc on each level's bracket under the repeater where its swap happens
    (style `qec chain swap`);
  - `order=sequential`: AdaptiveDistillation.jl's `swap_order = :sequential` (P33, P34): one
    character per span length, any `n_R`; links that join later carry the codes the span has had;
  - `round sep=<dim>`: spacing of stacked rounds (0pt = automatic).
  - `level labels`: names each level at the right of the picture (`\qecchainlevelformat`, style
    `qec chain level`).
  - Placements may write `0` for `X`.
  The defaults draw exactly what v0.11 drew.
- Tests: `tests/composite.tex`, five new pages in `tests/chain.tex`, and four expected-failure
  tests (`chain-order`, `chain-rounds`, `chain-seq-length`, `composite-wires`).
- Reference sheet and manual: the composite gadget and the new `\qchain` options.

## v0.11.1 (2026-10-15)

- `\qchain` pictures sit on their node row (`baseline=-0.5ex`), so a label next to one, such
  as a table's row label, lines up with the nodes.
- `paper_figs/`: QuLtikz figures for the paper draft "Adaptive Entanglement Distillation Under
  Realistic Noise", one per applicable section, as PDFs (`make paper-figs`).

## v0.11 (2026-10-14)

Repeater chains and multi-round distillation (designed with Noah, see CLAUDE.md):

- `\qchain[opts]{n_R}{placement}{codes}`: the protocol composition diagram of the TQE
  paper's Figs. 5, 6 and 16, driven by the package's placement string (`CCC`, `3XX`, ...).
  Every level of the swap tree gets a dotted bracket, labelled `C_i` (or the codes with
  `labels=codes`); X levels stay blank and a digit stacks its codes.
- `\qrswap[opts]{name}{L}{R}`: the swap at a repeater, on its two registers only, so it works
  at every level of the tree.
- `qec to=k` on `\qencode`/`\qsynd`: the syndrome set runs as a classical wire to the decoder k
  rows away, replacing both stubs.
- `\qchannel[opts]{label}`: the noisy channel as a wavy stretch of wire.
- `\qnode[opts]{rows}{name}`: translucent bands grouping each node's registers.
- `qec count=N` on `\lvl`: blocks per wire (`R=0 ×729`).
- New `\qecset` keys: `node color`, `channel width`, `count format`.
- `examples/`: CCC and 3XX on 3R with 913, FT and bare, and their composition diagrams;
  `make` builds them and `make check` checks their protocol structure.
- Reference sheet: a "Repeater chains" page. Manual: a "Repeater chains" section.

## v0.10.1 (2026-10-14)

- Sites in neighbouring columns overlapped: quantikz's column nodes already reach about
  .33em past the cells. A `\qsite` region is now `site padding` (new key, default 2pt)
  wider than its cells, so neighbours are `column sep` − 4pt apart.
- Bigger transmission arrow head: `arrow head` 5mm (was 3.5mm) and new key
  `arrow head width` 7pt (was a fixed 2.5pt). A one-wire `\qtransmit` reserves room for
  the head in its cell, so the wire leaves from the tip and the next column moves over.
- Manual: the swap example no longer restarts a memory row, so it shows the default
  (only A and B leave the swap).

## v0.10 (2026-10-14)

- New gadgets (ROADMAP 9):
  - `\qmeasure[opts]{wires}{basis}{type}`: logical measurement, a D shape. The rows
    become classical after it (`qec level out=R` keeps them quantum).
  - `\qdistill[opts]{wires in}{wires out}{name}{rounds}`: entanglement distillation. The
    right edge spans the kept rows (top, or bottom with `qec flip`), the others stop, and
    there is a herald stub.
  - `\qconvert[opts]{wires}{from}{to}`: code conversion / switching, a parallelogram.
  - `\qtele[opts]{name}{D}{A}{B}`: teleportation-based EC on three rows, a hexagon with
    circled ports. D and A stop, the data leaves on row B, and there is a Bell-outcomes
    stub.
- Quantum networks:
  - `\qtransmit[opts]{wires}{destination}`: a block arrow labelled "to destination".
  - `\qsite[opts]{wires}{steps}{name}`: a translucent region behind part of the circuit
    naming the site where it happens. It takes `qec site color=...` and
    `qec site label=below`.
- New `\qecset` keys: `measure bulge`, `teleport point`, `arrow head`, `site color`,
  `site opacity`, `site font`, `stub background`.
- **Appearance change:** stub labels no longer get a white box by default (inside a
  `\qsite` it showed as a patch). `\qecset{stub background=white}` restores v0.5–v0.9.
- `qec level out` now works on every gadget that takes a wires argument.
- Reference sheet: a page for the new gadgets, and a network example.

## v0.9 (2026-10-14)

- New `\qecset{level colors={0=black, 1=blue!70!black, ...}}`, off by default: quantum and
  logical wires and the `\lvl` markers take the colour of the level set by `\lvl` or
  `qec level out`. Symbolic levels work as keys (`R=red`). Classical wires and rows
  without a level stay black; `level colors={}` switches it off again.
- README with rendered images of the reference sheet (`docs/*.png`, `make readme-png`).
- Manual `docs/qultikz-doc.tex` (built by `make`): every macro and key with its default,
  the convention, error messages and common pitfalls.
- Tooling: `make LATEX=lualatex check` and `make LATEX=xelatex check` pass (each engine
  builds into its own `build-<engine>/`).

## v0.8 (2026-10-14)

- New `\qexpand[gategroup options]{gadget name}`: the zoom-in frame (a `\gategroup`,
  dashed and rounded, name below) as one macro. Styles `qec expand` and
  `qec expand label` restyle every frame. The reference sheet's two-level example uses it.

## v0.7 (2026-10-14)

- `\qswap[qec ports out]` circles the outputs of rows A and B with the input labels;
  `qec ports out={A'}{B'}` uses other labels. Same size and padding as the inputs.

## v0.6 (2026-10-14)

- New option `qec level out=R` on `\qsource`, `\qencode`, `\qsynd` and `\qdecode`: the
  gadget's rows take level R's wire type (thick unless R = 0) from the next column on,
  with no `\lvl` cell. A later `\setwiretype` or `\lvl` in the row overrides it.

## v0.5 (2026-10-14)

- New node key `qec stub length=<dim>` sets one gadget's classical stub length
  (the global `\qecset{stub length=...}` stays the default).
- Stub labels are drawn on the background colour, so they stay legible where they cross a
  wire.
- Reference sheet documents `qec flip`, `qec out={}` and `qec stub length` as the tools
  against stub collisions; the smoke test no longer has one (checked by `check.py`).

## v0.4 (2026-10-14)

- Argument errors name the macro and the cell instead of failing deep inside pgf:
  non-numeric or zero `wires`, `\qctrl` with k = 0 or a non-integer k, a `\qctrl` target
  outside the diagram, and gadgets (including `\qswap`'s four rows) that reach past the
  last row. Example:
  `Package qultikz Error: \qswap in cell 2-2 reaches row 5, but the diagram has only 4 rows`.
- `make check-errors` (also run by `make check`) compiles `tests/errors/*.tex` and
  asserts that each fails with the message in its `% expect:` header.

## v0.3.1 (2026-10-14)

- quantikz version guard: the log reports (as `\PackageInfo`, never a warning) whether
  quantikz is the tested 2023/05/24 release, newer or older, and confirms that all
  three quantikz hooks were installed. A missing `\resetwiretypes` hook now warns.

## v0.3 (2026-10-14)

- **Renamed to QuLtikz.** The package file is now `qultikz.sty`
  (`\usepackage{qultikz}`); the reference sheet is `qultikz-demo.tex`. All macros and
  keys keep their names (`\qsource`, `\qecset`, `qec flip`, ...).
  `\usepackage{qecgadgets}` keeps working through a shim that loads `qultikz`.

## v0.2 (2026-10-14)

- **Breaking:** `\qswap[opts]{name}{A}{A_m}{B_m}{B}` replaces `\qswap[opts]{wires}{name}`.
  The four labels fill the port circles automatically (empty label = no circle), and the
  two memory rows stop at the swap without `\setwiretype{n}`. `\setwiretype{...}` later in
  a stopped row restarts it. `\qport` still works for manual circles.
- Logical wires: new wire type `l`, drawn with `logical wire width` (default 1.6pt).
  `\lvl{R}` sets its row to logical for any R other than 0, and `\lvl{0}` back to physical.
  The `\qctrl` connector follows its row's wire type.
- Port circles have a fixed size (`port size`, default 15pt), are centred on their wires,
  and the swap box is padded so they stay inside it.
- `\qdecode` with an empty `r` no longer reserves space for the corner note.
- Repository tooling: Makefile, regression tests, `scripts/check.py`.

## v0.1 (2026-10-14)

- Initial gadgets: `\qsource`, `\qencode`, `\qsynd`, `\qdecode`, `\qswap`, `\qlgate`,
  `\qctrl`, level markers `\lvl`, `\qecset` options, reference sheet and examples.
