# QuLtikz

Gadget-level diagrams of quantum error correction and quantum-network protocols, on top of
[quantikz](https://ctan.org/pkg/quantikz). One convention runs through every figure:

1. **Gadget kind = shape.** Sources are a box with an output fan, an encoder is a box that
   widens to the right, syndrome extraction is a trapezoid, decoders are a trapezoid with a
   doubled wide edge, and the entanglement swap is a tall box with circled ports.
2. **Implementation = the text on the shape and the marks at its corner** (name, validation,
   type; `r` in a badge, an FT pill for a fault-tolerant gadget, a flag for a herald).
3. **Encoding level = the wire.** `\lvl{R}` writes a wire's level on it, and each level is
   drawn thicker. Classical data travels on double lines with arrow heads.

Since v1.0; `\qecset{legacy look}` draws as v0.14 did (slashed `R=1` markers, funnel encoders,
labelled stubs).

![QuLtikz reference sheet](docs/reference-sheet.png)

## Usage

Put `qultikz.sty` next to your `.tex` file or in your TEXMF tree. It needs quantikz ≥ 1.0
and works with pdfLaTeX, LuaLaTeX and XeLaTeX.

```latex
\usepackage{amsmath}
\usepackage{qultikz}
...
\begin{quantikz}[row sep={1.15cm,between origins}]
  \qsource{2}{SPDC}{herald}{$\ket{\Phi^+}$} & \lvl{0} & \qencode{1}{Steane}{1} & \lvl{1} & \\
  & \lvl{0} & \qencode{1}{Steane}{1} & \lvl{1} &
\end{quantikz}
```

| Macro | Gadget |
| --- | --- |
| `\qsource[opts]{wires}{name}{validation}{type}` | ancilla / cat / entanglement source |
| `\qencode[opts]{wires}{name}{rounds}` | encoder, level R−1 in, level R out |
| `\qsynd[opts]{wires}{Pauli string}{type}` | syndrome extraction |
| `\qdecode[opts]{wires}{type}{r}` | decoder (keeps the level; consumes r rounds of syndromes) |
| `\qswap[opts]{name}{A}{A_m}{B_m}{B}` | entanglement swap; the memory rows stop |
| `\qlgate[opts]{P_i}{R}`, `\qctrl[opts]{k}` | logical single- and multi-qubit gates |
| `\lvl{R}` | level marker |
| `\qmeasure[opts]{wires}{basis}{type}` | logical measurement (rows turn classical) |
| `\qdistill[opts]{in}{out}{name}{rounds}` | entanglement distillation |
| `\qconvert[opts]{wires}{from}{to}` | code conversion / switching |
| `\qcomposite[opts]{wires}{name}{detail}` | composite gadget: one box for a sub-circuit drawn elsewhere |
| `\qtele[opts]{name}{D}{A}{B}` | teleportation-based EC step |
| `\qtdecode[opts]{wires}{name}{r}` | teleport decoder (a decoder named *teleport*; the level stays) |
| `\qpostselect[opts]{wires}{type}{r}` | post-selection: extraction that heralds instead of correcting |
| `\qevaluate[opts]{k}{label}` | readout: where a Bell pair's fidelity is read (rows k apart) |
| `\qideal[opts]{wires}{steps}{label}` | hatched band: an ideal (noiseless) span; `qec ideal` hatches one gadget |
| `\qtransmit[opts]{wires}{destination}` | send the state to another location ("to Bob") |
| `\qsite[opts]{wires}{steps}{name}` | translucent region marking the network site of part of the circuit |
| `\qrswap[opts]{name}{L}{R}` | entanglement swap at a repeater (two registers, any level) |
| `\qchannel[opts]{label}` | the noisy channel on a link |
| `\qnode[opts]{rows}{name}` | band grouping a node's registers |
| `\qchain[opts]{n_R}{placement}{codes}` | protocol composition diagram (TQE paper Fig. 16); `rounds=box`, `swaps`, `order=sequential` |
| `\qexpand[gategroup opts]{name}` | zoom-in frame around the circuit of one gadget |
| `\qheader[opts]{steps}{text}` | column header: a bracket over the first row |
| `\qtree[opts]{n_R}{placement}{codes}` | the swap tree in the left margin of a chain circuit, on its `\qnode` bands |

Useful options include `qec ft`, `qec to={k}{c}` (route the syndromes to a decoder k rows down,
c columns right), `qec outcome={frame}`, `qec flip`, `qec out={...}`, `qec level out=R`,
`qec ports out`, `qec ideal`, `qec site color=red`, `qec site label=below` and
`\qecset{level widths={2=2.6pt,3=3.6pt}}`.
Bad arguments stop with an error that names the cell, e.g.
`\qswap in cell 2-2 reaches row 5, but the diagram has only 4 rows`.

![Protocol and network gadgets](docs/network-gadgets.png)

### Repeater chains and multi-round distillation

`\qchain{3}{CCC}{}` draws a protocol's composition the way the TQE paper does: nodes on a
line, each link's code underneath, and a dotted bracket for every level of the swap tree.
The placement string is the package's (`CCC`, `3XX`, `CXX`, ...).

![Composition of CCC and 3XX on three repeaters](docs/composition-3r.png)

The circuit parts are:

- `\qrswap`: the swap at a repeater;
- `qec to=k`: an encoder's syndromes routed to the receiver's decoder;
- `\qchannel`: the link noise;
- `\qnode`: node bands;
- `qec count=N`: blocks per wire.

With them, a protocol's full circuit can be drawn row by register. `examples/` has CCC and
3XX on 3R with 913, FT and bare. Below is the bare CCC:

![CCC on three repeaters, bare](docs/ccc-3r-913-bare.png)

![Worked examples](docs/examples.png)

## Documentation

- `qultikz-demo.pdf`: the reference sheet. It has every gadget, a page of options with
  their defaults, and the worked examples above.
- `build/docs/qultikz-doc.pdf` (run `make`): the manual. It covers every macro and key,
  the error messages, and common pitfalls.
- [`paper_figs/`](paper_figs/README.md): a gallery of larger figures, one per section of a
  paper draft on entanglement distillation: cat states, syndrome extraction, swap trees,
  full FT protocol circuits, and the notation explained with examples.

QuLtikz was called `qecgadgets` before v0.3. `\usepackage{qecgadgets}` still works
through a shim, and every macro kept its name.

## Development

```sh
make            # demo, manual and tests into build/
make check      # log + PDF-geometry checks (PyMuPDF) and expected-failure tests
make LATEX=lualatex check   # likewise for LuaLaTeX / XeLaTeX
make png        # render everything to build/png/ for review
make svg        # the paper figures as SVG in build/svg/ (for documentation sites)
make readme-png # refresh docs/*.png
```

You need TeX Live with quantikz, GNU make, poppler (`pdftoppm`, `pdftocairo`) and Python 3 with
`pip install pymupdf`. `CLAUDE.md` has the development notes, `ROADMAP.md` the plan and
`CHANGELOG.md` the history.
