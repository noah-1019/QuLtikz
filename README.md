# qecgadgets

Gadget-level diagrams of quantum error correction and quantum-network protocols, on top of
[quantikz](https://ctan.org/pkg/quantikz). Each gadget kind has its own shape, the shape
carries the name of the implementation, and the encoding level is marked on the wires
(logical wires are drawn thick).

```latex
\usepackage{amsmath}
\usepackage{qecgadgets}   % qecgadgets.sty next to your .tex, or in your TEXMF tree
...
\begin{quantikz}
  \qsource{2}{SPDC}{herald}{$\ket{\Phi^+}$} & \lvl{0} & \qencode{1}{Steane}{1} & \lvl{1} & \\
  & \lvl{0} & \qencode{1}{Steane}{1} & \lvl{1} &
\end{quantikz}
```

`qecgadgets-demo.pdf` (build it with `make`) is the reference sheet: every gadget, its
macro, and two worked examples. Development notes live in `CLAUDE.md`.
