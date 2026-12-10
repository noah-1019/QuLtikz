# Figures for "Adaptive Entanglement Distillation Under Realistic Noise"

One QuLtikz figure for each section of the draft that a gadget-level picture fits. Each figure
is a standalone `.tex` source with its `.pdf` next to it. The `s6_protocol_*.pdf` figures are the circuits
in `../examples/`, built again with this folder's settings.

```sh
make paper-figs        # rebuild every PDF here (build files go to build/paper_figs/)
make svg               # then convert each figure to build/svg/<name>.svg, fonts outlined
```

Every figure here reads **`qultikz.cfg`**: the paper's level colours and a white page (so the
SVGs stay legible on dark web pages). `make paper-figs` puts this folder on `TEXINPUTS`, for the
figures in `hiearchial/` and the `s6_protocol_*` copies of `../examples/` too. Compiling a
figure by hand from this folder picks it up as well; from anywhere else, run
`TEXINPUTS=paper_figs: pdflatex ...`. Change a setting there, never in a figure. The notation
drawings (`notation_src/`) do not read it: they stay monochrome.

Every source's header comment describes what it shows, and can serve as a caption draft.

**`notation.pdf`** explains the notation itself, for introducing the framework in the paper:
- the three rules;
- every wire glyph and every gadget, with what its text fields mean;
- node bands, sites and zoom-ins;
- a worked example (one round of distillation on a link, read step by step);
- the composition diagrams and placement strings;
- a glossary of every symbol, following the draft's Table I.

Its last section maps each glyph to its QuLtikz macro. That section is for the authors, not
the paper.

`notation.tex` does not need QuLtikz: every drawing in it is a precompiled PDF in
`notation_figs/`. To use it in Overleaf, upload `notation.tex` and the `notation_figs/` folder
side by side; it also needs amsmath, amssymb, array, booktabs, stmaryrd and graphicx, all of
which Overleaf has. The drawings' sources are in `notation_src/` (one standalone file each),
and `make paper-figs` rebuilds them. `make check` verifies that `notation.tex` still compiles
without QuLtikz.

| Section | File | Shows |
| --- | --- | --- |
| II Network model | `s2_swap_tree.pdf` | The swap tree of 3R with `level labels` and swap discs, and the placements `3XX` and `111` with composite boxes. |
| II Network model | `s2_zoom_levels.pdf` | How a protocol is built up: (a) `111` on 3R as a tree of rounds (composite boxes, swap discs); (b) the same protocol as a circuit of composite rounds and repeater swaps; (c) one composite box opened into the encoder and decoder it stands for. |
| II Introduction | `s2_gadgets.pdf` | The five gadgets (cat state, syndrome extraction, encoder, decoder, entanglement swap), and one protocol built from them: one round of 913 on each link of a one-repeater chain, then the swap. |
| III.A Classical control gates | `s3a_classical_control.pdf` | A classically controlled $X_2$ applied dynamically, and the same correction done by Pauli frame tracking, $b_i \leftarrow b_i + \{U, S_i\}$, after the readout. |
| III.B Cat state preparation | `s3b_cat_state.pdf` | The cat-source gadget, unverified and verified, and the $m = 4$ circuits each stands for. The verified cat checks $Z_1Z_i$ ($i = 2, 3, 4$) with one fresh verifier qubit per pair $(1, i)$, as AdaptiveDistillation.jl simulates it, and is kept only if all three read 0. |
| III.C Syndrome extraction | `s3c_syndrome_extraction.pdf` | Bare extraction of the 513 stabilizer $ZXXZI$ and its one-ancilla circuit (not FT). Shor-style extraction consuming a verified cat, and its one-round circuit: cat qubit $i$ coupled to data qubit $i$, $X$-basis readout of the cat and the parity $s$ ($r$ rounds, folded by `agree`). |
| III.D Encoding | `s3d_encoding.pdf` | The encoder (level $R-1 \to R$) as one round of the four 513 generators, repeated $r$ times and folded by `agree`. |
| III.E Decoding | `s3e_decoding.pdf` | The receiver's decoder: $r$ rounds of the generators, then the lookup table on $s \oplus s'$ against the sender's syndrome set. The correction goes into the Pauli frame, and the block keeps its level. |
| III.F Entanglement swap | `s3f_entanglement_swap.pdf` | The logical swap: bare measurement of $\bar X\bar X$ and $\bar Z\bar Z$ on the memory blocks (not FT). The transversal swap: transversal CNOT, $H^{\otimes n}$ and measuring all $n$, decoded by lookup (FT). |
| IV Concatenated rounds | `s4_hierarchical.pdf` | (a) two rounds of 913 on a link as composite boxes, inner then outer ($913 \circ 913 = [\![81,1,9]\!]$, block counts on the wires); (b) the outer box opened into the encoder and decoder at level 1; (c) syndrome extraction, decoding and the transversal swap at level 2. |
| IV Hierarchical gadget composition | `hiearchial/syndrome_rounds_513.pdf`, `hiearchial/encoding_513o513.pdf` | Multi-round syndrome measurement of $XZZXI$ (513), and multi-round encoding $513 \circ 513$, each at three zoom levels (see `hiearchial/README.md`). |
| V.A Input vs output fidelity | `s5a_multiround.pdf` | The protocols of Fig. 24 as compositions: 913 on 0R, and `1XX`, `2XX`, `3XX` on 3R. |
| V.B Heatmaps | `s5b_heatmap_protocols.pdf` | The five protocols of Figs. 25–27 (913, 913→913, 913→913→913, 913→923→933, 923→923→923) on 0R, 1R and 3R, every round on every link before the swaps. |
| VI Protocol configuration | `s6_protocol_configuration.pdf` | Every placement of up to three 913 rounds on the 3R chain: `XXX`, `1XX`, `X1X`, `XX1`, `11X`, `1X1`, `X11`, `111` (= CCC), `2XX`, `X2X`, `XX2`, `3XX`, `X3X`, `XX3`. |
| Appendix | `s6_full_{3xx,ccc}_ft.pdf` | The complete FT circuits of `3XX` and `111` (copies of the examples) with a dashed frame around each round, the circuits the composite boxes stand for. Both ends finish with the ideal teleport decode (hatched; the blocks keep level 3) and the readout of $F$. |
| VI Layouts | `s6_layout_gallery.pdf` | Six placements of three rounds on 3R as trees with composite boxes and swap discs: `3XX`, `21X`, `2X1`, `111`, `X3X`, `XX3`. |
| VI Swap order | `s6_swap_order.pdf` | The doubling tree against the sequential chain: `3XX`/`3XXX` (rounds before the swaps) and `111`/`1101` (rounds between them). |
| VI Protocol configuration | `s6_protocol_ccc_3r_913_{ft,bare}.pdf`, `s6_protocol_3xx_3r_913_{ft,bare}.pdf` | The full gadget circuits of CCC and 3XX on 3R with 913, FT and bare, each ending in the ideal decode of both end blocks and the readout. |

The appendix tables (cat-state and syndrome-extraction specifications, notation) hold data,
not pictures, so they have no figure here.

Every figure uses the same level colours, set once in `qultikz.cfg`: `0=black, 1=blue!70!black, 2=red!75!black, 3=green!45!black, R-1=blue!70!black, R=red!75!black`.
