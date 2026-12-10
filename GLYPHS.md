# Proposed glyphs (IMPROVEMENTS.md items 2, 4 and 12)

**Status: accepted by Noah and implemented in v0.14** (see CHANGELOG.md). The mock-ups below were
made before the code existed; the reference sheet's "Readout and ideal gadgets" page shows the real
glyphs. One change from the proposal: the bare 3R circuits get the ideal end decode too, because the
v6 paper's main results read every protocol out after an ideal decode.

Proposals for the gadgets the figures cannot draw yet, and for the two notation questions open
in CLAUDE.md (decision 6). The pictures are mock-ups built from the existing shapes plus plain
TikZ keys ([`docs/glyph-proposal.tex`](docs/glyph-proposal.tex)), so they show what the glyphs
would look like before any package code exists. Each proposal follows the convention: the shape
says what kind of gadget it is, the text says how it is implemented, and the wire carries the level.

Summary:

| AdaptiveDistillation.jl | Proposed glyph | New API |
| --- | --- | --- |
| `TeleportDecoder` | the `\qtele` hexagon on one row; the level stays | `\qtdecode[opts]{wires}{name}{r}` |
| `Perfect(g)`, one gadget | the gadget's own shape, hatched | node key `qec ideal` |
| `Perfect(g)`, a span | hatched band behind the circuit, like `\qsite` | `\qideal[opts]{wires}{steps}{label}` |
| `Evaluate` | a diamond on each end's row, joined by a dotted line | `\qevaluate[opts]{k}{label}` |
| `LogicalPostselect` | extraction trapezoid with a `herald` stub | `\qpostselect[opts]{wires}{type}{r}` |
| `ChannelSource` | `\qsource` followed by `\qchannel` on Bob's row | none (an idiom) |
| `LocalDecoder` | the decoder, text `local` | none (`\qdecode{1}{local}{r}`) |
| swaps (item 4) | the tall box; text = `transversal` / `logical` / `BSM` | none |

## Item 2: the end of an FT protocol

![End decode mock-ups](docs/glyph-proposal-1.png)

**What `TeleportDecoder` is.** Knill-style teleported error correction of one block: at the block's
own party it prepares a fresh encoded Bell pair with the same codes, swaps the block into it
transversally, and returns the pair's other end, corrected. Its arity is (1, 1). The block that
comes out is still encoded with the same codes, and `Evaluate` reads its logical `X̄`, `Z̄`.

**Proposal.**

- **(a) Noisy teleport decode: `\qtdecode[opts]{wires}{name}{r}`.** The `\qtele` hexagon on the
  block's own row, with no ports. The locally prepared pair is hidden inside, the way
  `\qcomposite` hides a sub-circuit.
  - The text reads `teleport`, with `r` as a corner note like the decoder's.
  - The stub is `Bell outcomes`, as on `\qtele`.
  - The hexagon already means "teleportation-based EC". This is the same gadget with the Bell
    pair drawn inside instead of on two more rows.
- **The level stays R.** The block is corrected, not unencoded, so the `\lvl{0}` after the end
  decode goes away. Panel (c) shows that `\lvl{0}`, which is today's drawing. With it gone the
  exception in decision 4 disappears, and decision 2 ("the decoder keeps the level") holds
  without exceptions.
- **(b) Ideal decode: the key `qec ideal`.** `Perfect(TeleportDecoder(codes))` is the paper's
  ideal readout, so the ideal decode is the same hexagon, hatched. The hatching is the
  general mark for `Perfect`, so it is not a second decoder glyph.
- **(d) The readout of every protocol figure:**
  - each end block gets `\qtdecode[qec ideal, qec out={}]{1}{teleport}{}`;
  - then `\qevaluate` (next section) joins A and B.

**Why not the alternatives.**

- *A dashed decoder outline for "ideal"*: dashed and rounded already means an opened `\qexpand`
  frame, so dashing would blur that rule.
- *Doubling the outline*: doubled means a closed composite. Hatching is the only unused mark.
- *Hatching survives black-and-white printing and SVG*: it is a TikZ pattern, which
  pdftocairo keeps.

## Item 12: the gadgets QuLtikz cannot draw yet

![Missing gadget mock-ups](docs/glyph-proposal-2.png)

### (e) `Perfect(g)`: ideal span

`Perfect` is a wrapper that turns off every noise source inside one gadget. That gadget can be a
whole sub-protocol, so it needs two forms with one mark:

- **One gadget:** the node key `qec ideal`. It hatches the shape, works on every gadget, and
  leaves the text, ports and stub as they are.
- **A span:** `\qideal[opts]{wires}{steps}{label}`.
  - It is a hatched grey band behind the circuit, built like `\qsite`. It is a `\gategroup` on
    the background layer, it can share a cell, and it carries no level.
  - The label defaults to *ideal*, written above the band's top-left corner.
  - It is grey and hatched where sites are coloured and plain, so a span inside a site stays
    readable.
- The `\qecset` keys are `ideal pattern` (default `north east lines`) and `ideal color`
  (`black!28`).

### (f) `Evaluate`: where fidelity is read

`Evaluate` declares the `XX` and `ZZ` observables of a Bell pair whose ends are on two
(usually far apart) rows. It does nothing to the state and returns both wires unchanged.

- **The glyph:** `\qevaluate[opts]{k}{label}`. It draws a small white diamond on this row and
  another k rows away, joined by a dotted vertical line, with the label (e.g.
  `F_{\mathrm{end}}`, math mode) above the top diamond.
- **The wires go straight through:** the diamond is not a gadget box. Wires on the rows in
  between cross the dotted line untouched.
- **Why a probe mark rather than a shape:**
  - It is an observation, not an operation, so it should not look like a gadget.
  - It should not look like a measurement either: the D shape means a destructive logical
    measurement, and the rows turn classical after it.
  - The diamond is the one simple mark the notation does not use yet.
- `\qevaluate` can sit mid-circuit as a probe, so it does not end
  the rows.

### (g) `LogicalPostselect`: a heralding decoder

`LogicalPostselect` makes the same measurement as `LogicalDecoder`, but it applies no correction.
Instead it heralds acceptance when every outer syndrome reads 0.

- **The glyph:** `\qpostselect[opts]{wires}{type}{r}`.
- **The shape is the syndrome-extraction trapezoid without the doubled edge.** The doubled edge
  is what marks the decoder's *correction*, and post-selection extracts and checks without
  correcting.
- **The stub is `herald`.** `\qdistill` uses the same stub, and it is the other heralded
  gadget, so "a `herald` stub" means "this gadget can reject the run" everywhere.
- The text is *post-select*, with the code (`type`) and the `r` note in the corner.
- The level stays, like the decoder's.

### (h) `ChannelSource`: a source that already carries an error

`ChannelSource` compiles to a Bell pair, then a Pauli channel with a prescribed Bell-diagonal
error on Bob's qubit. The existing parts already draw exactly that:

```latex
\qsource{2}{Bell}{}{} & & \lvl{0} & \\
& \qchannel{\mathcal{E}_{\mathrm{bd}}} & \lvl{0} &
```

- **No new glyph.** A dedicated glyph would hide where the error sits (Bob's side only).
- **When it stands for a coarse-grained hop** (a lower round's logical output), name the channel
  after that round, for example `\qchannel{\bar{\mathcal{E}}_1}`.

### (i) `LocalDecoder`: re-decoding every tile

`LocalDecoder` re-decodes every inner tile of a concatenated block. It is a decoder, and the
difference is in how it is implemented, so by rule 2 it is text:

- it is written `\qdecode{1}{local}{r}`;
- this completes the decoder vocabulary: `lookup` (innermost code), `outer` (one outer level),
  `local` (every tile of the inner level) and `teleport` (every level at once).

**No new glyph.**

## Item 4: one swap glyph

![Swap mock-ups](docs/glyph-proposal-3.png)

The three looks already share one shape, the tall box with rotated text, so the decision is only
about the text and the ports:

- **The text names the implementation:**
  - `transversal` in FT circuits (j);
  - `logical` in bare circuits (k);
  - `BSM` only where no implementation is chosen (the generic gadget row in `s2_gadgets`, the
    notation glyphs and `s2_zoom_levels`) (l).
  - The shape already says "Bell measurement", so `transversal BSM` repeats it.
- **The repeater swap is `\qrswap`.** It acts on the repeater's two registers, at any level of
  the tree. `\qswap` stays for the four-row drawing that names Alice, Bob and their memories.
- **Circled ports only where the figure names the rows (m).** `\qrswap` already takes the two
  port labels, `\qrswap[qec out={}]{transversal}{L}{R}`. Protocol circuits leave them empty,
  because the node bands already name the rows.
- **No stub in circuits** (`qec out={}`), as every protocol figure already does.

## Other open choices, decided

- **Item 10, splitting a protocol per level:** no helper. `s2_zoom_levels` is the pattern to
  follow: one figure per level, with `\qcomposite` boxes for the rest. Picking the figure for
  each level is an editorial choice that a macro would only hard-code. `\qecset{compact}` covers
  the density problem.
- **Ports on `\qtdecode`:** none. The pair it uses is internal to it; to show the pair, draw
  `\qtele` on three rows.

## Implementation notes

- **New macros and keys:**
  - `\qtdecode`, `\qpostselect` and `\qevaluate` are expandable gadget macros, like the
    others.
  - `qec ideal` is a node key: a `postaction` pattern on the shape's background path, so every
    shape gets it for free.
  - `\qideal` reuses `\qsite`'s code with a pattern fill.
- **Dependency:** the TikZ `patterns` library. It is part of TikZ, so CLAUDE.md's dependency
  rule allows it.
- **Changes to existing figures:**
  - The FT examples and `s6_full_*_ft` swap `\qdecode[qec out={}]{1}{teleport}{} & \lvl{0}`
    for `\qtdecode[qec ideal, qec out={}]{1}{teleport}{}` followed by `\qevaluate`.
  - `check_protocol` then expects the end rows to stay at level 3.
- **Tests:**
  - one test per glyph, with geometry checks:
    - the hatch inside the shape;
    - the diamonds on the right rows;
    - the dotted line's extent;
    - the stub labels;
  - one expected-failure test for `\qevaluate` with k = 0 and for a k outside the circuit.
