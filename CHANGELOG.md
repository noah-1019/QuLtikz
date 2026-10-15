# Changelog

## v0.3.1 (2026-10-14)

- quantikz version guard: the log reports (as `\PackageInfo`, never a warning) whether
  quantikz is the tested 2023/05/24 release, newer or older, and confirms that all
  three quantikz hooks were installed. A missing `\resetwiretypes` hook now warns.

## v0.3 (2026-10-14)

- **Renamed to QuLtikz.** The package file is now `qultikz.sty`
  (`\usepackage{qultikz}`); the reference sheet is `qultikz-demo.tex`. All macros and
  keys keep their names (`\qsource`, `\qecset`, `qec flip`, ...).
  `\usepackage{qecgadgets}` keeps working through a shim that loads `qultikz`.

## v0.2 (2026-10-14)

- **Breaking:** `\qswap[opts]{name}{A}{A_m}{B_m}{B}` replaces `\qswap[opts]{wires}{name}`.
  The four labels fill the port circles automatically (empty label = no circle), and the
  two memory rows stop at the swap without `\setwiretype{n}`. `\setwiretype{...}` later in
  a stopped row restarts it. `\qport` still works for manual circles.
- Logical wires: new wire type `l`, drawn with `logical wire width` (default 1.6pt).
  `\lvl{R}` sets its row to logical for any R other than 0, and `\lvl{0}` back to physical.
  The `\qctrl` connector follows its row's wire type.
- Port circles have a fixed size (`port size`, default 15pt), are centred on their wires,
  and the swap box is padded so they stay inside it.
- `\qdecode` with an empty `r` no longer reserves space for the corner note.
- Repository tooling: Makefile, regression tests, `scripts/check.py`.

## v0.1 (2026-10-14)

- Initial gadgets: `\qsource`, `\qencode`, `\qsynd`, `\qdecode`, `\qswap`, `\qlgate`,
  `\qctrl`, level markers `\lvl`, `\qecset` options, reference sheet and examples.
