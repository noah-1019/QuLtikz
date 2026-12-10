# QuLtikz: a figure language for quantum networking

2026-12-09 · Noah Plant

> Repository copy of the design doc at <https://claude.ai/artifact/JQSii9giS3ibFPpELjJSkT> (as of rev 10,
> 2026-12-09). The doc's two diagrams are written out as text below, and its two mock-ups are
> `docs/language-proposal-1.png` and `docs/language-proposal-2.png`. Phase 1 has since been built as v1.0 (see
> `CHANGELOG.md`). Where the build departs from this design: wire widths are 0.8 / 1.6 / 2.6 / 3.6 / 4.6 pt for
> levels 0–4 (physical wires keep quantikz's width), and the core layer of style tokens is not separated yet.
> v1.1 added the legend (`\qlegend`, `\qecset{legend rounds}`); v1.2 built "What the language adopts" items 1, 2, 3
> and 5 (see the status column below), and the 3R figures now carry a legend that names their zoom level, so
> their gadgets have no `r` badge.
> `LANGUAGE_PROPOSAL.md` holds decisions A–G with their mock-ups.

## Purpose

QuLtikz becomes the one figure language for two projects. The first is the paper *Adaptive Entanglement
Distillation Under Realistic Noise*. The second is a planned quantum networking textbook covering abstract
algebra, error correction, distillation, networks and network tomography.

Today QuLtikz (v0.14) is a LaTeX package on top of quantikz, and it draws protocol circuits at the gadget level.
This document sets three things: the rules every figure follows, the software that produces the figures, and the
order of the work. The paper's circuit figures come first (v1.0); the book's other kinds of figure come after.

It is written for the paper's and the book's co-authors.

## Describe once, draw many views

A figure is a view of one value at one zoom, never a separate drawing to keep in step by hand.

- **The values** are what the book is about: a Pauli, a stabilizer code, a channel or Bell-diagonal state, a
  network, a protocol, a compiled program.
- **The views** are what a reader sees. A stabilizer drawn as a check matrix, as a Tanner graph and as errors on a
  circuit are three views of one value, so they cannot disagree.
- **The precedent.** AdaptiveDistillation.jl already compiles a protocol once and simulates it at every noise
  point. Figures follow the same pattern: describe once, draw at every zoom.
- **Hand-written figures stay possible.** A one-off figure uses the same LaTeX macros the generator writes, so it
  looks the same.

## Visual channels

Each visual channel has one meaning in every chapter, and is never used for decoration.

| Channel | Meaning, book-wide | Status |
| --- | --- | --- |
| Shape (the body) | the kind of operation: creates, raises the level, reads, joins, changes the code | decided |
| Thickness | encoding level: 0.5, 1.4, 2.4 and 3.6 pt for levels 0 to 3, in black | decided 2026-12-09 |
| Colour | Pauli type: X and Z, with Y as their mix; a colour-blind-safe pair, not red and green | proposed |
| Line style | quantum: a single line; classical: a double line with an arrow at the consumer | decided |
| Hatching | ideal: noiseless (`Perfect`) | decided |
| Diamond | a measurement point: where a fidelity is read, or where a tomography probe measures | proposed |
| Doubled outline vs dashed frame | a closed vs an opened composite | decided |

The encoding level moved from colour to thickness to free colour for the Pauli type. Every chapter needs to tell
X from Z, from group elements in the algebra chapter to probe Paulis in tomography.

## The zoom ladder

Every figure sits on one of five zoom levels. Every level keeps the same rows (node registers) and the same
left-to-right order, so opening a box replaces it in place. Each level opens a box of the level above it.

| Zoom level | What one box is | Chapters drawn mostly at this level |
| --- | --- | --- |
| Network | a link or a span of the swap tree; a crossed circle is a swap | networks, network tomography |
| Round | one round: an encoder and the decoder that reads it | distillation |
| Gadget | one gadget: a source, encoder, decoder or swap | error correction, distillation |
| Gate | one gate, drawn with quantikz as today | error correction |
| Pauli frame and tableau | one Pauli string, or one row of a stabilizer tableau | abstract algebra, error correction |

The abstract algebra chapter is the bottom level of the same language, not a separate notation.

## The gadget grammar

A gadget's body says what it does to a block; marks on the body say how it does it. The text on the body names
the implementation (`lookup`, `outer`, `teleport`, `transversal`).

| Body | What it does | Gadgets |
| --- | --- | --- |
| Box with an output fan | creates pairs or ancillas | Bell source, cat source |
| Wedge, narrow to wide | raises the level by one | every encoder |
| Trapezoid, wide edge up | reads a syndrome | syndrome extraction, every decoder, post-selection |
| Tall box over two rows | joins two blocks | entanglement swap |
| Parallelogram | changes the code | code switch |
| D | measures the block out | logical measurement |
| Rounded box, doubled outline | stands for a sub-circuit drawn elsewhere | a round, any composite |

| Mark | Means |
| --- | --- |
| Doubled wide edge | corrects |
| Flag | can reject the run (a herald) |
| Hatching | ideal: noiseless |
| Black `FT` pill on the corner | fault tolerant; the settings (cats, rounds, vote) are stated once, in the legend |
| White badge (`r1`) | this gadget departs from the legend's settings |
| Small number on a wire | the row's level changes here |
| Arrow to a tag (`frame`) | where a classical outcome goes |

Noah decided seven questions on 2026-12-09, each as recommended:

| # | Decision |
| --- | --- |
| A | The teleport decoder uses the decoder body with the text `teleport`; the hexagon goes |
| B | Fault tolerance is a black `FT` pill |
| C | A small number marks every change of level on a row; the pair count is written once, at the source |
| D | The gadget view labels rounds with column headers; a dashed frame always means an opened composite |
| E | The receiver's level rises at the sender's encoder column, in the program's order: encode, channel, decode |
| F | v1.0 makes the new look the default; macro names and arguments stay; a legacy switch restores the old look |
| G | The horizontal composition diagram (`\qchain`) stays for figures of the network alone; a vertical swap tree sits in the margin of circuits |

The mock-ups compare today's glyphs with the new ones, and redraw the fault-tolerant CCC protocol over three
repeaters.

![The grammar: today's glyphs (QuLtikz v0.14) beside the proposed ones, and the table of bodies and marks](docs/language-proposal-1.png)

![CCC over three repeaters, [[9,1,3]] in every round, fault tolerant: the proposed gadget-level drawing with the swap tree in the margin, above today's version](docs/language-proposal-2.png)

## Architecture

QuLtikz becomes a family: a LaTeX layer that draws, and a small Julia front end that turns values into LaTeX. One
description feeds every figure through one LaTeX layer.

1. **Sources**, described once as Julia values:
   - *Protocols*: AdaptiveDistillation.jl programs and their gadgets.
   - *Codes and Paulis*: QuantumClifford stabilizers and Pauli strings.
   - *Networks and states*: graphs, links, probes; Bell-diagonal states, channels.
2. **QuLtikz.jl, the Julia front end**: an adapter per source package; `view(value; zoom, time)` writes a `.tex`
   snippet.
3. **QuLtikz, the LaTeX layer** (works on Overleaf with no Julia):
   - *core* (phase 1): style tokens (X/Z colours, level widths, fonts, marks), read by every library;
   - *circuit* (phase 1): today's package, the v1.0 grammar;
   - *network*: graphs, swap trees, the time view;
   - *pauli*: check matrices, Tanner graphs;
   - *state*: Bell-diagonal states, channels.
4. **Outputs**: the paper (Overleaf, no Julia), the textbook (committed snippets), the docs site (committed SVGs),
   and a plot theme (Makie, generated from the core's tokens).

AdaptiveDistillation.jl does not own the textbook's figures. It is a research simulator tied to one paper, and its
internals change. Instead, it provides one adapter to the front end, as QuantumClifford does for the algebra and
code chapters.

## Shared style tokens

One token file holds every style value: the X and Z colours, the level widths, fonts and sizes, mark sizes, and
the band and hatch tones. Two things are generated from it:

- the LaTeX settings that every QuLtikz library reads;
- a plotting theme (Makie, and pgfplots if the book uses it).

A threshold plot and a circuit on the same page then share fonts, line widths and Pauli colours. Changing a token
restyles every diagram and plot in the paper and the book at once.

## Reproducibility and tests

Every figure is a script that writes a `.tex` snippet, and the paper and the book commit the snippets. They
therefore build on Overleaf with no Julia, and a figure can be traced to the script that made it.

- **Figures.** A check regenerates every snippet and reports any that changed.
- **QuLtikz.** `make check` (geometry checks on the built PDFs and expected-failure tests) passes on pdfLaTeX,
  LuaLaTeX and XeLaTeX before any change lands.
- **Generator.** AdaptiveDistillation.jl's tests compile what its emitter writes against QuLtikz. There is no CI,
  so these tests run locally and are skipped when LaTeX is missing.
- **Docs.** The documentation site keeps committed SVGs, so building it never needs LaTeX.

## Borrowed from classical practice

Classical networking and computing have drawn layered systems for decades, and most of what they learned carries
over. This section lists what they draw, how they keep complexity in check, and what this language takes from them.
The practices are named from memory and have not been checked against their sources.

### What they draw

- **Networking.**
  - Protocol stacks (OSI, TCP/IP) and encapsulation diagrams: a packet drawn as nested headers around a payload.
  - Sequence diagrams: one vertical lifeline per node, time running down, messages as arrows between lifelines (RFC
    ladder diagrams, ITU message sequence charts). UML adds `loop`, `alt`, `opt` and `par` fragments. Lamport's
    space-time diagrams slant each message to show its delay.
  - Physical topology, with the logical or overlay topology drawn over it.
  - State machines, such as TCP's connection states.
  - Packet formats: RFC-style bit-field layouts.
- **Hardware.** Hierarchical schematics, where a block is a symbol with ports and opening it shows a sub-schematic
  with the same ports; bus notation, a slash and a number for `n` bundled wires (quantikz's `/n` comes from it);
  timing diagrams; register-transfer and block diagrams.
- **Software.**
  - UML: structure (class, component, deployment) and behaviour (sequence, activity, state) as separate diagrams.
  - Kruchten's 4+1 view model: logical, process, development and physical views, tied together by scenarios.
  - The C4 model: four zoom levels of one system (context, containers, components, code). Every diagram is at one
    level, says which, and has a key. It is the closest existing analogue to the zoom ladder.
  - Diagrams generated from the model: Graphviz, PlantUML and Mermaid (diagrams as code), netlistsvg (schematics from a
    netlist), TensorBoard (a network graph whose named scopes expand and collapse).

### How they keep complexity in check

1. **Hierarchy with fixed interfaces.** A box is defined by its ports, and opening it never changes them, so a
   high-level picture can be trusted.
2. **Several views of one model.** Structure, behaviour, time and deployment are separate diagrams, each simple,
   instead of one diagram that shows everything.
3. **Layering by service.** A layer talks only to the layers above and below it, so a diagram of one layer treats the
   rest as a black box.
4. **Aggregation.** Bus widths, bundled links and "×N" stand in for repeated structure.
5. **A small, fixed vocabulary with a key.** A reader learns a dozen symbols once.
6. **Control flow drawn compactly.** `loop`, `alt` and `par` boxes instead of every repetition unrolled.

### What maps onto quantum networks

| Classical practice | Quantum network analogue | Status in QuLtikz |
| --- | --- | --- |
| C4 zoom levels, a key on every diagram | the zoom ladder; `\qlegend` | done (v1.2): `\qlegend{zoom=<rung>, ...}`; the 3R examples and the composition diagrams carry one |
| Hierarchical schematic, same ports when opened | a closed composite opened in place (`\qexpand`) | drawn by hand; nothing checks that the ports match |
| Bus width | block counts (`×81`), bundled wires | done |
| Encapsulation, headers around a payload | concatenation: a 513∘513 block is level-1 blocks wrapped by an outer code | done (v1.2): `\qencap{code/n, ...}` |
| Protocol stack | the quantum network stacks of the literature (physical, link, network, application) | gadgets are not mapped to layers |
| Physical topology with an overlay | physical links under the distilled and swapped spans (the swap tree is the overlay) | `\qchain` and `\qtree` draw the overlay; v1.2: the `qnetwork` view (links, spans, probe paths) |
| Sequence and space-time diagrams | pair generation, classical messages with their delay, swap timing, memories waiting | v1.2: the time view (`qtimeview`); durations still made up |
| `loop`, `alt`, `par` fragments | `r` rounds, a herald's accept or reject, hops in parallel | in circuits, rounds are a badge and heralds a flag; in the time view, `\qtframe{loop}` and `\qtframe{alt}` |
| State machine | a repeater node's control: wait, cutoff, retry | none |
| Generated, collapsible diagrams | figures generated from a compiled program | the phase 2 generator; not built |

### What the language adopts

In order of value for the effort:

1. **C4's rules.** Each figure sits at one zoom level, says which, and carries a legend. The legend is built (v1.1),
   and names the zoom level since v1.2 (`zoom=`).
2. **A space-time view in the sequence-diagram style**, as the time view: one lifeline per node, classical messages as
   slanted arrows whose slope is their delay, an idle memory as a lifeline segment that degrades, and `loop r` and
   `alt herald` frames in place of badges and flags. The field has no standard for this view, and distributed
   systems has the most to lend.
3. **An encapsulation view of concatenated codes**: nested blocks, drawn like a packet's headers, for the error
   correction and distillation chapters.
4. **An interface check when a composite opens.** The generator verifies that an opened round has the same wires as
   its closed box, as hierarchical schematics are checked.
5. **Topology with an overlay** for the networks and tomography chapters: the physical graph, with distilled spans and
   probe paths drawn over it.
6. **Later:** a state-machine view of node control (cutoffs, retries), once the simulator models it; collapsible
   interactive diagrams on the docs site, generated from a program as TensorBoard draws its graphs.

## Roadmap

The paper comes first: phase 1 is everything its figures need, and the later phases add what the book needs.

1. **Phase 1: the paper (QuLtikz v1.0).**
   - Separate a core layer that holds the style tokens.
   - Build the circuit library's new look per decisions A to G: level widths and tags, the wedge encoder, the
     marks, the routed classical arrows, and the margin swap tree.
   - Redraw the paper's protocol figures and the documentation's copies in the new look.
2. **Phase 2: generation.**
   - Start a Julia front end, `QuLtikz.jl`.
   - Give AdaptiveDistillation.jl an adapter for it: spans keep the gadget value, the compiler records op times,
     and decoders are paired with their encoders into rounds.
   - Add the time view.
   - From then on the paper's protocol figures are generated rather than hand-laid.
3. **Phase 3: the book's libraries.** Make an inventory of the book's figures, chapter by chapter. Then build the
   network, Pauli and state libraries in the order the chapters need them, with a QuantumClifford adapter for the
   algebra and code chapters.
4. **Phase 4: data plots.** Generate the plotting theme from the shared tokens.

## Open questions

- [ ] Does colour mean the Pauli type book-wide, and which colour-blind-safe X/Z pair?
- [ ] The book's chapter outline, from which the figure inventory is built (Noah)
- [ ] Production: the publisher, greyscale printing, Overleaf, and whether readers may make figures in Python
- [ ] Names: QuLtikz for the whole family, and the Julia package's name
- [ ] For the time view: how a link is timed (where the source sits, how long transport takes), so the program
      records real durations
- [ ] Which of the classical practices above to adopt, and whether a figure names its zoom level in its caption or
      on the drawing
