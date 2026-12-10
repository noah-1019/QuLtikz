---
paths:
  - "qultikz.sty"
  - "qecgadgets.sty"
  - "tests/**"
  - "docs/**/*.tex"
---

# How qultikz hooks into quantikz (read before changing the .sty)

Verified against quantikz 1.0.1 (2023/05/24), file
`tikzlibraryquantikz2.code.tex`. Line numbers below refer to that file.

## Execution order inside a diagram

- The `quantikz` environment is a `tikzcd` matrix. Cells run **row by row, left to
  right**. A cell in row 2 runs after every cell of row 1, including those in later columns.
- `\gate[...]{...}` (l. 1105) expands to `|[inner sep=...]|` + code. Everything after it in
  the cell, including our trailing code, is typed into the **cell node's text** (math
  mode, inside a box). `\pgfmatrixcurrentrow/column` are valid there, so per-cell
  bookkeeping (`\qec@stoprow`, ports, argument checks) goes after the `\gate`.
- The visible gadget node is **not** created in the cell. `\gate` appends
  `\gate@end{style}{label style}{options}{text}` to `\tikzcd@atendsavedpaths`, which
  runs after the matrix is complete (in `\endtikzcd`, l. 140ff). It draws a `fit` node
  over the cells `row..row+wires-1`, and cells that don't exist are skipped silently.
  **Consequence:** TikZ keys in a gadget's `style={...}` run after the matrix ends, when
  `\pgfmatrixcurrentrow` is the last row. A key that must act per cell (level
  propagation, output ports) cannot be implemented as TikZ code. Instead the gadget macro
  runs `\qec@scanopts{opts}` in its cell tail. That parses `[opts]` under `/qec/scan`
  and ignores unknown keys. The same key also exists as a no-op TikZ key so the node style
  accepts it.
- `\gateinput/\gateoutput` (l. 1418) and `\gategroup` (l. 1516) append to
  `\tikzcd@atendlabels`, which runs after the gate nodes.
- Order at the end of the diagram: `\tikzcd@savedpaths` (the wires), then
  `\tikzcd@atendsavedpaths` (gates), then `\tikzcd@atendlabels`, then `\tikzcd@atendslices`,
  then `\resetwiretypes`.
  To run checks before anything is drawn, `\gpreto` them onto `\tikzcd@savedpaths`
  (`\qec@needrow`). On `\tikzcd@atendsavedpaths` they would run too late: an arrow (a
  `\qctrl` connector) to a row that doesn't exist fails in `\tikzcd@savedpaths` first.
  Both macros are reset at the start of every diagram.
- While it draws, `\endtikzcd` redefines `\errmessage` (to point at the "culprit arrow"),
  and that breaks `\PackageError`. Deferred errors restore the saved original:
  `\let\errmessage\tikzcd@errmessage` in a group (see `\qec@rowcheck`).

## Wires

- Every non-empty cell ends with `\wire{a}` (`execute at end cell`, l. 1758), and empty
  cells call it too (l. 119). It draws the wire **from the left neighbour into this
  cell**: `\fullwire{l}{l}{a}{}`.
  The type `a` is resolved **at the end of this cell** from `wire@type@<row>` (set by
  `\setwiretype`, global) and `wire@type@override@<row>-<col>`. So a `\setwiretype`
  inside a cell already applies to the wire entering that cell. A `\lvl` cell's left
  segment therefore has the new level's type.
- qultikz wraps `\fullwire` (guarded by `\ifdefined\fullwire`):
  - type `l` (logical) is drawn as a single `\arrow` with `qec logical line`;
  - `\qec@autotype` also applies the deferred per-row state below.
- **Deferred per-row state.** A cell can't set the type of a row whose earlier cells run
  later (rows below). Instead it records `qec@dead@<row> = <col>` (stopped rows: the
  memory rows of `\qswap`) or `qec@pend@<row> = <col>` (pending type from
  `qec level out`). `\qec@autotype` applies the state when it resolves a cell with
  column > `<col>` in that row. The `\setwiretype` hook clears both. All of it is
  forgotten in the `\resetwiretypes` hook at the end of each diagram.
- Pending state stores a wire **type** (`qec@pendtype@<row>`) and an optional level.
  `qec level out=R` gives the type from R, and `\qmeasure` gives type `c` with no level.
- Labels handed to `\gateinput/\gateoutput` are used after the cell has ended. Pass
  their **text** (`\edef` + `\unexpanded\expandafter`), never a macro that is local to the
  cell (see `\qtele`'s `qec ports out`).
- `\qsite` is a `\gategroup` with quantikz's `background` key. That draws it on the
  `background` layer, under the wires (`quantback`) and the gadgets (`main`).
- **Row levels** (for `level colors`): `qec@lvl@<row>` holds the detokenized level of the
  row's current wire. `\lvl` sets it, and so does an applied pending level; any
  `\setwiretype` clears it. `\qec@ink` turns it into `draw=<colour>,` for the `\fullwire`
  wrapper (q and l wires only, never c/b).
- `\qec@lvlkind` (expl3 `\str_if_eq:nnTF`) compares its argument **unexpanded**. Hand it
  the level's text (`\expandafter`), never a macro that holds the level.
- `\setwiretype` is defined with `\newcommand` plus an optional argument, so the real
  macro is `\csname\string\setwiretype\endcsname`. Hook that one, not `\setwiretype`.

## Repeater-chain parts

- `\qnode` bands are drawn at the end of the diagram (appended to `\tikzcd@atendsavedpaths`), on
  the `background` layer. Their height comes from the cell centres of the band's own column and
  the neighbouring rows, and their width from quantikz's `col` nodes. The `row` nodes can't be
  used: they also fit every gate that starts in the row, so a two-row Bell source would
  stretch a one-row band.
- `qec to` flags the target cell as `qec@synin@<row>-<col>`. `\qdecode`'s style list expands
  `\qec@decout` in the cell, before `\gate` stores it, so the decoder drops its stub. Only a
  decoder **below** the encoder sees the flag, because its cell runs later. The flags are
  forgotten in the `\resetwiretypes` hook (`\qec@resetsyn`).
- **No `$` in a cell's `|[...]|` options.** tikz-cd typesets every node of the cell in math
  mode, its labels included. Labels passed through options (`\qchannel`) take math content,
  wrapped in `\ensuremath`.
- `\qchain` is expl3 (parsing, fp arithmetic) calling drawing helpers defined with normal
  catcodes (`\qec@chain@node` and the rest). TikZ syntax written under `\ExplSyntaxOn` would
  lose its spaces and colons.
- In expl3, a `~` right after a control word is swallowed like any space. Use `\c_space_tl`
  in messages (`\int_use:N \x \c_space_tl characters`).

## Macro shape rules

- Gadget macros are `\NewExpandableDocumentCommand`: quantikz has to see `|[...]|` at
  the start of the cell after expansion. Anything non-expandable (`\PackageError`,
  `\xdef`, `\pgfkeys`) must come **after** the `\gate[...]{...}` in the cell. Use only
  expandable tests (etoolbox `\ifblank`, `\ifnumgreater`, `\qec@ifnum`) before it.
  An expandable test must close every conditional *before* it produces tokens that end up
  inside `\detokenize` (see `\qec@stripminus`). Otherwise you get "Incomplete \if".
- `\gate` `\edef`s its options. Anything inside `style={...}` that must reach the node
  verbatim needs `\unexpanded{...}`, which is how `[opts]` gets passed through.
- Numbers that reach `\gate[wires=...]` must be valid integers even when the user's
  argument isn't. Pass `\qec@w{#2}` (falls back to 1) and report the error from the tail.

## Shapes

- Custom shapes inherit the rectangle's anchors and border (`\qec@inheritrect`), so
  quantikz's wire ends and `fit` logic are unchanged. Draw anything that must reach
  beyond the node rectangle (trapezoid overhang) in the background path. Never move the
  anchors.

## TeX pitfalls already hit

- `\qec@getcorners` must subtract `outer sep`, or every shape grows by the outer sep.
- Multi-wire labels are `\smash`ed (`\qec@vbody`). Otherwise quantikz inflates the
  spanned rows to the label height.
- Port circles: a fixed `minimum size` (`port size`) and `inner sep=0pt`. With a
  label-dependent size, `A_m` got a bigger circle than `A`.
- `pdftoppm` at 150 dpi makes some 0.8pt wires look thicker than others. Judge widths
  with PyMuPDF (`check.py`), not from PNGs.
- A dimension stored as a string must never directly follow a digit: `4\qec@x/3` with
  `\qec@x` = `7.1pt` is 47.1pt/3. Write `\qec@x*4/3`.
- In a `tabular`, `\\[len]` only stretches a row to at least that depth. A `\qchain` or
  quantikz picture is deeper already, so rows touch. Space them with `\addlinespace[...]`
  (booktabs) or `\noalign{\vspace{...}}`.
- `make` compares whole-second mtimes: a file edited in the same second as its PDF was built
  counts as up to date. `touch` it again (after a `sleep 1`) when a rebuild seems ignored.
- The Makefile captures console output in `*.stdout`. Never `*.out`, which is hyperref's
  bookmark file (the manual uses hyperref).
- `check.py`'s `wire_rows` picks the y values with the most horizontal stroke. Long outlines
  (site and node bands) and decoder edges lined up in a column can beat real wires. `segments`
  skips translucent drawings, and the chain checks find rows from the `R=0` markers.
- PyMuPDF span boxes come from font metrics, and LuaTeX/XeTeX report taller ones. Compare
  text positions by the horizontal extent and the vertical centre (`ink_rect` in check.py).
- `\PackageError` text gets wrapped at 79 columns in the `.log`.
  `scripts/check_errors.py` compiles with `max_print_line=10000` so that expected
  messages can be matched.
- `\the` (`\the\rightskip`, `\the\dimen...`) produces characters of catcode 12, so `\ifx` never
  matches it against a `\def`ined `0.0pt` (letters `p`, `t`). Compare with `\detokenize{0.0pt}`.
- A justification test inside a `standalone` `varwidth` page proves nothing: the page is as wide as
  its longest line, so that line never stretches. Put the paragraph in a fixed-width `minipage`
  (`tests/legend.tex`).
- `\qecset` assigns globally: braces around it do not scope it. An example that sets `legend
  rounds` or `ft legend` must switch them off again (`legend rounds={}`), or later figures lose
  their badges.

## Views beyond the circuit (v1.2: `\qgadget`, `qtimeview`, `\qencap`, `qnetwork`)

- These are plain TikZ pictures, not quantikz: no cells, no `\gate`, so their errors (`\qec@viewerr`) need no
  cell bookkeeping. They draw on their own layers (`\qec@viewlayers`: background, qecband, qecwait, qecline,
  main), declared once; quantikz sets its own layer list per picture, so the two never clash.
- Never define a TikZ style with a short common name (`below/.style` overrode TikZ's own `below` and broke every
  label). New styles start with `qec`.
- TikZ's path parser does not expand macros or run `\ifblank` inside a path: branch to separate `\draw`
  commands (see `\qnetspan`).
- Braced math inside a shifted coordinate, `([yshift=3pt]{(6+13)/2},0)`, is read as a node name ("No shape
  named `(6+13'"). Compute the value with `\pgfmathsetmacro` first.
- A label node on a thick path inherits its line width (`\qnetspan`'s level-3 arc made black blobs of its
  labels): set the label's `line width` explicitly.
- `\qecset{legend rounds}`-style legends under a standalone circuit: box the circuit (`\sbox0{...}`) and set the
  legend in a `minipage{\wd0}`, so the legend is exactly as wide (the 3R examples). A `standalone` page without
  `varwidth` is an hbox, where `\par` is not allowed.
