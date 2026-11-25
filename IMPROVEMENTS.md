# Potential improvements (from writing the AdaptiveDistillation.jl docs, 2026-11-25)

Found while using QuLtikz's `paper_figs/` and `examples/` figures in the AdaptiveDistillation.jl
documentation. The docs keep copies of the sources they use in
`AdaptiveDistillation.jl/docs/figures/qultikz/` and convert them to SVG with
`docs/figures/build_qultikz.sh`. Items are ordered by priority within each group. Items marked
**NEEDS-NOAH** change the notation and need a decision first.

**Status (v0.13, 2026-11-25).** Done in QuLtikz: 1 (cat checks `Z₁Zᵢ`), 3 (decoders read
`outer`), 5 (`qultikz.cfg`; `paper_figs/qultikz.cfg` holds the paper's settings), 6 (symbolic
levels and `r` print as written), 7 (Shor-style circuit in `s3c`), 8 (`make svg`), 9
(`\qecset{background=white}`, on in the paper's cfg), 10 in part (`\qecset{compact}`; no
per-level split helper, and none is planned: see GLYPHS.md), 15 (committed and pushed as v0.13),
16 (README links the gallery). Decided: 2, 4 and 12 follow [GLYPHS.md](GLYPHS.md), which Noah
accepted (design decision 6 in CLAUDE.md); 4 is applied (swap text names the implementation), and
the new glyphs for 2 and 12 are ROADMAP item 16. Elsewhere: 11, 13 and 14 are work in
AdaptiveDistillation.jl and the paper repo (the docs can now build from `paper_figs/` with
`make svg` instead of keeping copies).

## Correctness of the figures

1. **The verified cat checks the wrong pairs.** `paper_figs/s3b_cat_state.tex` (and its README entry)
   verifies neighbouring pairs, `Z₁Z₂, Z₂Z₃, Z₃Z₄`. AdaptiveDistillation.jl checks `Z₁Zᵢ`, one fresh
   ancilla per pair `(1, i)` (`Simulate._cat_circuit`, `checks = :pairwise`), and so does the paper's
   text (Sec. "Cat-state preparation"). Both schemes catch every single fault, but the figure should
   show the circuit that was simulated. The docs use a corrected copy: in the verified circuit, every
   check ancilla takes one CNOT from cat qubit 1 and one from cat qubit `i`.
2. **The FT end decoder breaks the decoder rule.** The protocol figures draw `TeleportDecoder` as
   `\qdecode{1}{teleport}{}` followed by `\lvl{0}`, so it is the one decoder that lowers the level,
   against design decision 2 (CLAUDE.md already lists this as open). Since the v6 paper reads every
   protocol out with an **ideal** decode, two glyphs are now needed: the noisy teleport decoder
   (perhaps `\qtele`-based, which already has the right ports) and an ideal readout decode (e.g. the
   decoder shape with a dashed outline, or a `qec ideal` key). **NEEDS-NOAH**
3. **"logical" means two things.** In the full protocol circuits, `logical` labels the level-2 and
   level-3 *decoders* (`LogicalDecoder`) and, in the bare version, the *swaps* (`LogicalSwap`). A
   reader comparing `ccc_3r_913_ft` with `ccc_3r_913_bare` cannot tell which is which by the label.
   Suggest `outer` (or the code, `913`) for the decoder type, and keep `logical`/`transversal` for
   swaps.

## Consistency of the notation

4. **Three looks for one swap.** `s2_gadgets` draws the swap as a plain `BSM` box, `s3f_entanglement_swap`
   as the tall box with circled ports (`logical BSM` / `transversal BSM`), and the full circuits as
   `\qrswap` with rotated `transversal` text and no ports. Rule 1 (kind = shape) suggests one glyph
   with the implementation as text; `\qrswap` could take the ports as an option.
5. **Level colours are on in some protocol figures and off in others.** `s2_zoom_levels` and
   `s6_full_3xx_ft` colour wires by level; `examples/ccc_3r_913_{ft,bare}.tex` do not. Put the paper's
   `\qecset{level colors=…}` in a shared style file (`qultikz-paper.sty` or a `\qecset{style=paper}`)
   that every figure loads, so a figure cannot forget it.
6. **Symbolic levels read oddly.** Generic figures label wires `R = R` and `R = R−1`, and decoders
   `r = r` (`s3c`, `s3e`, `s3f`). With a symbolic level, `level format` could print just `R` or
   `R−1`, and the decoder subscript just `r`.
7. **Shor-style extraction has no opened circuit.** In `s3c_syndrome_extraction` the bare extraction
   opens into its circuit but the Shor-style one is explained in prose. Draw its circuit (cat qubit `i`
   coupled to data qubit `i`, X-basis readout, parity) so both halves match.

## Output for the web

8. **No SVG target.** `make paper-figs` produces PDFs only; documentation sites need SVG or PNG. A
   `make svg` (or `make web`) that runs `pdftocairo -svg` on each figure into `build/svg/` would replace
   the docs' own script. pdftocairo outlines the glyphs, so the SVGs need no fonts.
9. **Transparent backgrounds disappear on dark themes.** Black strokes on a transparent background are
   invisible on dark pages; the docs work around it with CSS. A `\qecset{background=white}` (filling the
   standalone page) would make every export safe.
10. **Full protocol circuits are too dense below print width.** `ccc_3r_913_ft` and `s6_full_3xx_ft`
    are about 1,100 px wide on a docs page, where the `rounds: 3` field text and the `R=1 ×81` labels
    are 3–4 px tall. Options: a `\qecset{compact}` style that drops the block counts and field text, an
    option to scale fonts independently of the picture, or a standard way to split a protocol into one
    figure per level with `\qcomposite` boxes for the rest (as `s2_zoom_levels` does by hand).
11. **Copies drift.** The paper (`AD/paper_draft/v6/Figures/`), QuLtikz's `paper_figs/`, and now the
    package docs each hold their own copies of the same figures, so the cat fix (item 1) has to be
    made three times. A single figure library that the others `\input` or build from (with the paper
    and the docs only choosing which ones) would keep them in step.

## Missing glyphs

12. Gadgets that AdaptiveDistillation.jl has and QuLtikz cannot yet draw distinctly:
    - an ideal (noiseless) span, `Perfect(g)`: perhaps a grey or hatched band, like `\qsite`;
    - the readout, `Evaluate` (where fidelity is measured);
    - post-selection, `LogicalPostselect` (a decoder that heralds instead of correcting);
    - the coarse-grained hop, `ChannelSource` (a source that already carries an error);
    - a local re-decode of every tile, `LocalDecoder`.
    **NEEDS-NOAH** for each shape.

## Generating figures from the package

13. **A `to_qultikz` emitter in AdaptiveDistillation.jl (ROADMAP item 15).** The package's `Render`
    module already lowers a compiled `Program` to quantikz from its gadget spans, so the data model
    exists: each span has a gadget name and qubits, each qubit a party (for `\qnode` bands), and each
    block a `CodeTree` (for `\lvl` and `qec count`). A mapping `BellSource → \qsource`,
    `SyndromeEncoder`/`LogicalEncoder → \qencode`, `LookupDecoder`/`LogicalDecoder → \qdecode`,
    `TransversalSwap`/`LogicalSwap → \qrswap`, `NoiseChannel → \qchannel`, rounds and votes into the
    text fields, would draw the protocol figures from the program that was simulated, so they could not
    drift from the code. Rows would be one per block (the renderer's `wires = :bundle`). The `\qchain`
    composition diagram is simpler still: a `GGDistillation`'s placement and `swap_order` are exactly
    `\qchain`'s arguments.
14. **Golden tests across the two repos.** Once (13) exists, a test in AdaptiveDistillation.jl that
    emits the CCC and 3XX circuits and a `make check` in QuLtikz that compiles them would catch either
    side breaking the other.

## Housekeeping

15. The QuLtikz working tree has uncommitted changes (README, CHANGELOG, CLAUDE.md, the manual, the
    reference PNGs, `paper_figs/README.md`). The AdaptiveDistillation docs link to
    `github.com/noah-1019/QuLtikz`, so commit and push before the docs go live.
16. The README does not point to the `paper_figs/` gallery; a link to `paper_figs/README.md` would show
    new users the larger figures the package draws.
