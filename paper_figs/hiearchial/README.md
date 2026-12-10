# Hierarchical figures

Two circuits for Section IV (hierarchical gadget composition). Each is drawn at three zoom
levels, and each has a `.tex` source and its `.pdf`. `make paper-figs` rebuilds them.

| File | Shows |
| --- | --- |
| `syndrome_rounds_513.pdf` | Multi-round syndrome measurement of the 513 stabilizer $XZZXI$. The Shor-style extraction gadget ($r = 3$) ⇓ three rounds of extraction whose syndromes go to a classical register and a vote (`agree`) ⇓ round 1 at gate level: a verified 4-qubit cat (one qubit per non-identity Pauli), transversal controlled Paulis ($X$ on $A[1]$, $Z$ on $A[2]$, $Z$ on $A[3]$, $X$ on $A[4]$), $H$ on the cat, measurement, and the parity $s^{(1)}$. |
| `encoding_513o513.pdf` | Multi-round (concatenated) encoding $513 \circ 513 \to [\![25,1,3]\!]$, the level written on each wire and drawn thicker at each level (0, 1, 2). Two encoders in a row (25 qubits → 5 level-1 blocks → 1 level-2 block) ⇓ the five level-1 513 encoders, then the level-2 encoder. The level-2 encoder measures the logical generators $\bar X\bar Z\bar Z\bar X\bar I$, $\bar I\bar X\bar Z\bar Z\bar X$, $\bar X\bar I\bar X\bar Z\bar Z$, $\bar Z\bar X\bar I\bar X\bar Z$ across the five blocks, over $r$ rounds folded by `agree`. The five level-1 wires then form one level-2 block (the brace). |
