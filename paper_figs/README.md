# Figures for "Adaptive Entanglement Distillation Under Realistic Noise"

One QuLtikz figure for each section of the draft that a gadget-level picture fits. Each figure
is a standalone `.tex` source with its `.pdf` next to it. The `s6_protocol_*.pdf` figures are copies
of the circuits in `../examples/`.

```sh
make paper-figs        # rebuild every PDF here (build files go to build/paper_figs/)
```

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
| II Introduction | `s2_gadgets.pdf` | The five gadgets (cat state, syndrome extraction, encoder, decoder, entanglement swap), and one protocol built from them: one round of 913 on each link of a one-repeater chain, then the swap. |
| III.A Classical control gates | `s3a_classical_control.pdf` | A classically controlled $X_2$ applied dynamically, and the same correction done by Pauli frame tracking, $b_i \leftarrow b_i + \{U, S_i\}$, after the readout. |
| III.B Cat state preparation | `s3b_cat_state.pdf` | The cat-source gadget, unverified and verified, and the $m = 4$ circuits each stands for. The verified cat uses 3 verifier qubits on neighbouring pairs and is kept only if all three read 0. |
| III.C Syndrome extraction | `s3c_syndrome_extraction.pdf` | Bare extraction of the 513 stabilizer $ZXXZI$ and its one-ancilla circuit (not FT). Shor-style extraction consuming a verified cat ($r$ rounds, folded by `agree`). |
| III.D Encoding | `s3d_encoding.pdf` | The encoder (level $R-1 \to R$) as one round of the four 513 generators, repeated $r$ times and folded by `agree`. |
| III.E Decoding | `s3e_decoding.pdf` | The receiver's decoder: $r$ rounds of the generators, then the lookup table on $s \oplus s'$ against the sender's syndrome set. The correction goes into the Pauli frame, and the block keeps its level. |
| III.F Entanglement swap | `s3f_entanglement_swap.pdf` | The logical swap: bare measurement of $\bar X\bar X$ and $\bar Z\bar Z$ on the memory blocks (not FT). The transversal swap: transversal CNOT, $H^{\otimes n}$ and measuring all $n$, decoded by lookup (FT). |
| IV Hierarchical gadget composition | `s4_hierarchical.pdf` | Concatenation $913 \circ 913 \to [\![81,1,3]\!]$, with the block count on each wire and one colour per level. Then gadgets acting at level $R = 2$: syndrome extraction of $\bar X^{\otimes 9}$, decoding, and the transversal swap. |
| IV Hierarchical gadget composition | `hiearchial/syndrome_rounds_513.pdf`, `hiearchial/encoding_513o513.pdf` | Multi-round syndrome measurement of $XZZXI$ (513), and multi-round encoding $513 \circ 513$, each at three zoom levels (see `hiearchial/README.md`). |
| V.A Input vs output fidelity | `s5a_multiround.pdf` | The protocols of Fig. 24 as compositions: 913 on 0R, and `1XX`, `2XX`, `3XX` on 3R. |
| V.B Heatmaps | `s5b_heatmap_protocols.pdf` | The five protocols of Figs. 25–27 (913, 913→913, 913→913→913, 913→923→933, 923→923→923) on 0R, 1R and 3R, every round on every link before the swaps. |
| VI Protocol configuration | `s6_protocol_configuration.pdf` | Every placement of up to three 913 rounds on the 3R chain: `XXX`, `1XX`, `X1X`, `XX1`, `11X`, `1X1`, `X11`, `111` (= CCC), `2XX`, `X2X`, `XX2`, `3XX`, `X3X`, `XX3`. |
| VI Protocol configuration | `s6_protocol_ccc_3r_913_{ft,bare}.pdf`, `s6_protocol_3xx_3r_913_{ft,bare}.pdf` | The full gadget circuits of CCC and 3XX on 3R with 913, FT and bare. |

The appendix tables (cat-state and syndrome-extraction specifications, notation) hold data,
not pictures, so they have no figure here.
