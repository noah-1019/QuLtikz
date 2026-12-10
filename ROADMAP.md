# Roadmap

Work top to bottom. One item per commit. Every item is done only when `make check`
passes, the relevant PNGs have been inspected, and the reference sheet and
`CHANGELOG.md` are updated where the item changes the public API or appearance.

Items tagged **NEEDS-NOAH** depend on a design decision: ask Noah the stated question
first and record his answer in `CLAUDE.md` (Open questions section) before coding.

## P0: settle the semantics (done, see CLAUDE.md "Design decisions")

1. ~~**Wire meaning.**~~ Done: a wire is a code block, no wire-count check. Does one level-R wire stand for exactly one logical qubit?
   If yes: add an optional check (`\qecset{check wires=true}`) that warns when an
   encoder's input and output wire counts differ in ways the code parameters forbid,
   and make the zoom-in example map one logical wire to a braced group of n wires.
   Acceptance: documented rule in the reference sheet; a test that exercises it.
2. ~~**Decoder.**~~ Done: keeps level R, `r` = syndrome rounds. Confirm whether a decoder keeps the level (current drawing) or maps
   R -> R-1, and what `r` means. Adjust the reference-sheet text (and level marker
   handling if it changes level). Acceptance: reference sheet states the rule.
3. ~~**Multi-qubit gate and encoder fan.**~~ Done: trapezoid = control, X meaningless. Confirm the trapezoid = control reading and
   whether the X inside the hand-drawn encoder fan means something. If the X is
   meaningful, add it as an option on `qec block` (e.g. `qec crossed fan`).

## P1: robustness

4. ~~**quantikz version guard.**~~ Done in v0.3.1. At load time compare quantikz's date with the tested one
   (2023/05/24, v1.0.1) via `\@ifpackagelater` and emit a single informational warning
   if it differs. `make check` currently fails on package warnings, so make this one
   an info message (`\PackageInfo`) and assert in `check.py` that hooks are active
   (e.g. the logical-width test passing is the proof).
5. ~~**Argument validation with clear errors.**~~ Done in v0.4. `\qctrl{0}`, `\qswap` with fewer than four
   rows below it, non-numeric `wires`. Use `\PackageError` with a message naming the cell
   (`\the\pgfmatrixcurrentrow-\the\pgfmatrixcurrentcolumn`). Acceptance: add
   `tests/errors/*.tex` that are expected to fail, and a `make check-errors` target that
   asserts each fails with its expected message.
6. ~~**Stub collisions.**~~ Done in v0.5. Classical stubs can run into gadgets on the rows below
   (see `build/png/gadgets-1.png`: the 2-wire encoder's stub hits the Rep-3 encoder).
   Add a per-node key `qec stub length=<dim>` and document `qec flip`/`qec out={}` as the
   layout tools. Optional: draw the stub label with a white background so it stays
   legible over wires. Acceptance: gadgets.tex no longer shows the collision.
7. ~~**Automatic level propagation (optional, opt-in).**~~ Done in v0.6. `\qencode[qec level out=1]` makes
   its output rows logical from the next column without a `\lvl` cell. Implement with the
   same deferred per-row mechanism as stopped rows (see the internals rule file; a cell
   cannot set later rows' types directly). Acceptance: test asserting widths.

## P2: features

8. ~~**Swap output ports.**~~ Done in v0.7. Optional circles on the outputs (`qec ports out` key, or a second
   macro), same size and padding rules as the inputs. Acceptance: geometry test like
   `test_swap` for the right-hand side.
9. ~~**More gadget kinds (NEEDS-NOAH for every glyph).**~~ Done in v0.10 (approved glyphs: D measurement, distillation taper, parallelogram conversion, hexagon teleportation EC), together with `\qtransmit` and `\qsite` for networks. Candidates from Noah's protocols:
   teleportation-based EC step, code conversion / code switching, entanglement
   distillation, logical measurement. For each: propose a shape consistent with the
   convention (kind = shape, implementation = text), get approval, implement as a
   `qec ...` shape or option, add a reference-sheet row and a smoke-test entry.
10. ~~**Zoom-in helper.**~~ Done in v0.8. `\qexpand[<gategroup options>]{<gadget name>}` wrapping
    `\gategroup` with one consistent style (dashed, rounded, label below), so the
    "two levels of abstraction" figure is one macro. Acceptance: demo example uses it.
11. ~~**Level colours (optional).**~~ Done in v0.9. `\qecset{level colors={0=black,1=blue!70!black,...}}`
    tinting logical wires by level. Off by default.

## P2b: repeater protocols (done in v0.11)

- ~~Composition diagrams (`\qchain`), repeater swap, routed syndromes, channel marker, node
  bands, block counts; CCC and 3XX on 3R as examples.~~
- Open: a generator `\qchaincircuit{n_R}{placement}{codes}` that builds the whole circuit from the
  placement string (Noah chose hand-laid circuits for now, 2026-10-14). The Julia emitter
  (item 15) could produce the same circuits instead.

## P3: documentation and packaging

12. ~~`README.md` with a rendered image~~ (done) of the reference sheet (commit a PNG under `docs/`).
13. ~~A proper manual~~ (done) (`docs/qultikz-doc.tex`): every macro, every key with its default,
    the convention, and the pitfalls users hit (`row sep` too small for multi-wire labels,
    gadget macros must start a cell, quantikz inside tabular needs braces).
14. ~~Engine coverage~~ (done, v0.9 tooling): make `make LATEX=lualatex check` and `make LATEX=xelatex check`
    pass (expl3 helpers are engine-neutral; check fonts and `\pdfstrcmp`-free code).

## P2c: glyphs for the AdaptiveDistillation.jl gadgets (decided, see GLYPHS.md)

16. ~~**Glyphs.**~~ Done in v0.14. `\qtdecode`, `qec ideal`, `\qideal`, `\qevaluate`, `\qpostselect` as specified in `GLYPHS.md`.
    Then redraw the FT end decode in the four FT examples and `s6_full_*_ft` (ideal teleport decode,
    level stays 3, `\qevaluate` across A and B) and update `check_protocol`. Acceptance: one test
    per glyph with geometry checks, error tests for `\qevaluate`'s k, reference-sheet rows, manual
    entries, notation.tex rows, all three engines.

## P2d: the v1.0 language, phase 2 (LANGUAGE_PROPOSAL.md plan, FIGURE_LANGUAGE.md "Roadmap")

17. ~~**Legend.**~~ Done in v1.1. `\qlegend[columns=N]{items}`, `\qecset{ft legend=...}` and
    `\qecset{legend rounds=R}` (a badge only where `r` departs from the legend), decision B.
18. ~~**The legend in the figures.**~~ Done in v1.2, as part of FIGURE_LANGUAGE.md's "What the language
    adopts" (C4's rule: every figure names its zoom level and carries a legend). The four 3R circuits carry
    `\qlegend{zoom=gadget, ...}` with `legend rounds` (3 FT, 1 bare; no badges left) and, FT, `ft legend`;
    `composition_3r` carries `zoom=network`. `check_protocol` reads the legend. The `s6_protocol_*` copies in
    `paper_figs/` are rebuilt, so the v7 draft's copies need refreshing (tell Noah).
19. ~~**Standalone shapes.**~~ Done in v1.2: `\qgadget[opts]{kind}{text}` (`tests/free-gadgets.tex` checks a
    free decoder against the same decoder in a circuit: outline and FT pill).
20. **The time view.** Built in v1.2 (`qtimeview`, `tests/timeview.tex`) from the page-4 mock-up, with made-up
    durations. Still NEEDS-NOAH: how a link is timed (FIGURE_LANGUAGE.md's open question), so that figures
    use real durations, and whether the emitter should write time views.
20b. **Encapsulation and topology views.** Done in v1.2: `\qencap{code/n,...}` (nested blocks, like packet
    headers) and `qnetwork` (`\qnetnode`, `\qnetlink`, `\qnetspan`, `\qnetprobe`); tests `encap`, `topology`.
20c. **Interface check when a composite opens** (FIGURE_LANGUAGE.md "What the language adopts", item 4): the
    zoomed-in view's boundary rows and levels must match the closed box. Generator side (the Julia emitter
    knows both views); nothing to do in the package, which does not keep a model of the protocol.
20d. **Later:** a state machine for the herald/retry logic, and collapsible interactive diagrams (SVG with
    script). Not started.
21. **Core token layer.** FIGURE_LANGUAGE.md phase 1: move the style values (level widths, fonts, mark sizes,
    band and hatch tones; the X/Z colours once decided) into one token file that every library reads.
    Waits on the colour question (FIGURE_LANGUAGE.md "Open questions").

## P4: generating figures from Julia (separate work, coordinate with Noah)

15. A small emitter in Noah's Julia framework (or a `julia/` folder here) that turns a
    list of gadget records into a `quantikz` environment using these macros, with
    golden-file tests that compile the output. NEEDS-NOAH for the data model. Keep the
    LaTeX side stable and argument-positional so the emitter stays trivial.
