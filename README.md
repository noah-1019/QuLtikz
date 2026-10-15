# QuLtikz

Gadget-level diagrams of quantum error correction and quantum-network protocols, on top of
[quantikz](https://ctan.org/pkg/quantikz). One convention runs through every figure:

1. **Gadget kind = shape.** Sources are a box with an output fan, encoders add an input
   funnel, syndrome extraction is a trapezoid, decoders are a trapezoid with a doubled
   wide edge, and the entanglement swap is a tall box with circled ports.
2. **Implementation = the text on the shape** (name, validation, type, rounds).
3. **Encoding level = the wire.** `\lvl{R}` marks a wire's level. Logical wires
   (R ≠ 0) are drawn thick.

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
| `\qtele[opts]{name}{D}{A}{B}` | teleportation-based EC step |
| `\qtransmit[opts]{wires}{destination}` | send the state to another location ("to Bob") |
| `\qsite[opts]{wires}{steps}{name}` | translucent region marking the network site of part of the circuit |
| `\qexpand[gategroup opts]{name}` | zoom-in frame around the circuit of one gadget |

Useful options include `qec flip`, `qec out={...}`, `qec stub length=...`,
`qec level out=R`, `qec ports out`, `qec site color=red`, `qec site label=below` and
`\qecset{level colors={0=black,1=blue!70!black}}`.
Bad arguments stop with an error that names the cell, e.g.
`\qswap in cell 2-2 reaches row 5, but the diagram has only 4 rows`.

![Protocol and network gadgets](docs/network-gadgets.png)

![Worked examples](docs/examples.png)

## Documentation

- `qultikz-demo.pdf`: the reference sheet. It has every gadget, a page of options with
  their defaults, and the worked examples above.
- `build/docs/qultikz-doc.pdf` (run `make`): the manual. It covers every macro and key,
  the error messages, and common pitfalls.

QuLtikz was called `qecgadgets` before v0.3. `\usepackage{qecgadgets}` still works
through a shim, and every macro kept its name.

## Development

```sh
make            # demo, manual and tests into build/
make check      # log + PDF-geometry checks (PyMuPDF) and expected-failure tests
make LATEX=lualatex check   # likewise for LuaLaTeX / XeLaTeX
make png        # render everything to build/png/ for review
make readme-png # refresh docs/*.png
```

You need TeX Live with quantikz, GNU make, poppler (`pdftoppm`) and Python 3 with
`pip install pymupdf`. `CLAUDE.md` has the development notes, `ROADMAP.md` the plan and
`CHANGELOG.md` the history.
