#!/usr/bin/env python3
"""Automated checks for QuLtikz (qultikz.sty).

Usage:  python3 scripts/check.py [build_dir]      (normally via `make check`)

1. Logs: every .log under build_dir must have no TeX errors and no
   "Package qultikz/qecgadgets/quantikz Warning". Overfull boxes are reported, not fatal.
2. Geometry: the regression PDFs in build_dir/tests are opened with PyMuPDF
   (pip install pymupdf) and measured. Each tests/<name>.tex states in its header
   what is asserted here; keep the two in sync when you add a test.

Units are PDF points (bp). quantikz draws wires `thick` = 0.8pt = 0.797bp; logical
wires are \\qec@lww = 1.6pt = 1.594bp by default.

Exit status 0 means everything passed.
"""
import pathlib
import re
import sys

BUILD = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build")
THIN, THICK, TOL = 0.797, 1.594, 0.06

failures, warnings = [], []


def fail(msg):
    failures.append(msg)
    print(f"FAIL  {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"warn  {msg}")


def ok(msg):
    print(f"ok    {msg}")


# --------------------------------------------------------------------------- logs
def check_logs():
    # build/errors/ holds the expected-failure tests (scripts/check_errors.py)
    logs = sorted(l for l in BUILD.rglob("*.log") if l.relative_to(BUILD).parts[0] != "errors")
    if not logs:
        fail(f"no .log files under {BUILD}/ (run `make` first)")
    for log in logs:
        txt = log.read_text(errors="replace")
        errs = [l for l in txt.splitlines() if l.startswith("!") or re.match(r"^\S+\.tex:\d+: ", l)]
        pkg = re.findall(r"Package (?:qultikz|qecgadgets|quantikz) Warning:[^\n]*", txt)
        overfull = re.findall(r"Overfull \\hbox[^\n]*", txt)
        name = log.relative_to(BUILD)
        if errs:
            fail(f"{name}: TeX error: {errs[0]}")
        if pkg:
            fail(f"{name}: {pkg[0]}")
        for o in overfull:
            warn(f"{name}: {o}")
        if not errs and not pkg:
            ok(f"{name}: no errors or package warnings")
        # paper_figs/notation.tex must compile without QuLtikz (it includes precompiled PDFs),
        # so the notes can go to Overleaf with just its notation_figs/ folder
        if log.stem == "notation":
            (ok if "qultikz.sty" not in txt else fail)(f"{name}: compiles without QuLtikz")
            continue
        # version guard + hooks (ROADMAP 4): informational lines, see tests/version-guard.tex
        want = ("quantikz is newer than the tested 2023/05/24" if log.stem == "version-guard"
                else "quantikz 2023/05/24 is the tested version")
        if f"Package qultikz Info: {want}" not in txt:
            fail(f"{name}: missing version-guard info '{want}'")
        if "Package qultikz Info: all quantikz hooks installed" not in txt:
            fail(f"{name}: quantikz hooks not reported as installed")


# ----------------------------------------------------------------- PDF helpers
def segments(page, horizontal=True):
    """Stroked straight segments: (coord, lo, hi, width). coord = y for horizontal."""
    out = []
    for d in page.get_drawings():
        if d.get("color") is None:   # fill-only path, not a stroke
            continue
        if d.get("fill_opacity") is not None and d["fill_opacity"] < 0.99:
            continue                 # \\qsite / \\qnode regions: their outlines are not wires
        w = d.get("width") or 0
        for it in d["items"]:
            if it[0] != "l":
                continue
            p, q = it[1], it[2]
            if horizontal and abs(p.y - q.y) < 0.05 and abs(p.x - q.x) > 0.5:
                out.append(((p.y + q.y) / 2, min(p.x, q.x), max(p.x, q.x), w))
            if not horizontal and abs(p.x - q.x) < 0.05 and abs(p.y - q.y) > 0.5:
                out.append(((p.x + q.x) / 2, min(p.y, q.y), max(p.y, q.y), w))
    return out


def wire_rows(hsegs, n, ymin=None, ymax=None):
    """The n y-values carrying the most total horizontal length = the circuit's wires."""
    bins = {}
    for y, x0, x1, _ in hsegs:
        if (ymin is not None and y < ymin) or (ymax is not None and y > ymax):
            continue
        key = round(y * 2) / 2
        bins[key] = bins.get(key, 0) + (x1 - x0)
    best = sorted(bins, key=bins.get, reverse=True)[:n]
    return sorted(best), bins


def on_row(hsegs, y, tol=0.6):
    return [s for s in hsegs if abs(s[0] - y) < tol]


def circles(page):
    out = []
    for d in page.get_drawings():
        r = d["rect"]
        if any(it[0] == "c" for it in d["items"]) and 4 < r.width < 40 and abs(r.width - r.height) < 0.5:
            out.append(r)
    return out


def swap_box(page, cs):
    """White-filled rectangle that contains at least three port circles."""
    best = None
    for d in page.get_drawings():
        if d.get("fill") not in ((1.0, 1.0, 1.0),) or not any(it[0] == "re" for it in d["items"]):
            continue
        r = d["rect"]
        near = [c for c in cs if r.x0 - 3 < c.x0 and c.x1 < r.x1 + 3 and r.y0 - 15 < c.y0 and c.y1 < r.y1 + 15]
        if len(near) >= 3 and (best is None or r.height > best[0].height):
            best = (r, sorted(near, key=lambda c: c.y0))
    return best


def same(a, b, tol=TOL):
    return abs(a - b) < tol


# ------------------------------------------------------------------- the tests
def test_swap(doc):
    page = doc[0]
    found = swap_box(page, circles(page))
    if not found:
        return fail("swap: could not find the swap box with its port circles")
    box, ports = found
    if len(ports) != 4:
        return fail(f"swap: expected 4 port circles, found {len(ports)}")
    margin = min(min(c.y0 - box.y0, box.y1 - c.y1, c.x0 - box.x0) for c in ports)
    (ok if margin >= 1.5 else fail)(f"swap: port circles inside the box (min clearance {margin:.2f}bp, need >= 1.5)")
    ds = [c.width for c in ports]
    (ok if max(ds) - min(ds) < 0.3 else fail)(f"swap: port circles equal size {[round(d, 1) for d in ds]}")
    h = segments(page)
    for label, c in zip(["A", "A_m", "B_m", "B"], ports):
        y = (c.y0 + c.y1) / 2
        after = [s for s in on_row(h, y) if s[1] > box.x1 - 0.5]
        if label in ("A_m", "B_m"):
            (ok if not after else fail)(f"swap: memory row {label} stops at the box")
        else:
            (ok if after else fail)(f"swap: row {label} continues after the box")


def test_swap_ports(doc):
    page = doc[0]
    cs = circles(page)
    boxes = []
    for d in page.get_drawings():
        if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is not None and any(it[0] == "re" for it in d["items"]):
            r = d["rect"]
            inside = [c for c in cs if r.contains(c)]
            if len(inside) >= 3:
                boxes.append((r, inside))
    if len(boxes) != 2:
        return fail(f"swap-ports: expected 2 swap boxes, found {len(boxes)}")
    for n, (box, ports) in enumerate(sorted(boxes, key=lambda b: b[0].y0), 1):
        if len(ports) != 6:
            fail(f"swap-ports {n}: expected 6 port circles, found {len(ports)}")
            continue
        xc = (box.x0 + box.x1) / 2
        ins = sorted((c for c in ports if c.x1 < xc), key=lambda c: c.y0)
        outs = sorted((c for c in ports if c.x0 > xc), key=lambda c: c.y0)
        margin = min(min(c.y0 - box.y0, box.y1 - c.y1, c.x0 - box.x0, box.x1 - c.x1) for c in ports)
        (ok if margin >= 1.5 else fail)(f"swap-ports {n}: six circles inside the box (min clearance {margin:.2f}bp)")
        ds = [c.width for c in ports]
        (ok if max(ds) - min(ds) < 0.3 else fail)(f"swap-ports {n}: all port circles equal size")
        if len(ins) != 4 or len(outs) != 2:
            fail(f"swap-ports {n}: expected 4 input and 2 output circles, found {len(ins)} and {len(outs)}")
            continue
        rows_ok = all(same((o.y0 + o.y1) / 2, (i.y0 + i.y1) / 2, 0.3) for o, i in zip(outs, (ins[0], ins[3])))
        (ok if rows_ok else fail)(f"swap-ports {n}: output circles on rows A and B")
        din, dout = ins[0].x0 - box.x0, box.x1 - outs[0].x1
        (ok if same(din, dout, 0.3) else fail)(
            f"swap-ports {n}: outputs mirror the inputs (edge distance {din:.2f} vs {dout:.2f}bp)")
        h = segments(page)
        for o in outs:
            y = (o.y0 + o.y1) / 2
            centred = [s for s in on_row(h, y, 0.3) if s[1] >= box.x1 - 0.5]
            (ok if centred else fail)(f"swap-ports {n}: output circle at y={y:.1f} centred on its wire")


def test_swap_restart(doc):
    page = doc[0]
    found = swap_box(page, circles(page))
    if not found:
        return fail("swap-restart: could not find the swap box")
    box, ports = found
    h = segments(page)
    am, bm = [(c.y0 + c.y1) / 2 for c in ports[1:3]]
    (ok if [s for s in on_row(h, am) if s[1] > box.x1 - 0.5] else fail)(
        "swap-restart: A_m row restarts after the box with \\setwiretype{l}")
    (ok if not [s for s in on_row(h, bm) if s[1] > box.x1 - 0.5] else fail)(
        "swap-restart: B_m row stays stopped")
    # diagram 2 sits below the swap's classical stub label
    rows, bins = wire_rows(h, 4, ymin=box.y1 + 30)
    lengths = [bins[r] for r in rows]
    (ok if len(rows) == 4 and min(lengths) > 40 else fail)(
        f"swap-restart: next diagram has four full wires (lengths {[round(l) for l in lengths]})")


def test_wires(doc):
    page = doc[0]
    h = segments(page)
    rows, _ = wire_rows(h, 5)
    if len(rows) != 5:
        return fail(f"wires: expected 5 wire rows, found {len(rows)}")
    widths = [[s[3] for s in on_row(h, y)] for y in rows]
    (ok if all(same(w, THIN) for w in widths[0]) else fail)(f"wires: row 1 physical {sorted(set(round(w, 2) for w in widths[0]))}")
    (ok if all(same(w, THICK) for w in widths[1]) else fail)(f"wires: row 2 logical {sorted(set(round(w, 2) for w in widths[1]))}")
    r3 = on_row(h, rows[2])
    thick = [s for s in r3 if same(s[3], THICK)]
    thin = [s for s in r3 if same(s[3], THIN)]
    good = thick and thin and max(s[2] for s in thick) <= min(s[1] for s in thin) + 1.0
    (ok if good else fail)("wires: row 3 logical before the \\lvl{0} marker, physical after it")
    (ok if all(same(w, THICK) for w in widths[3] + widths[4]) else fail)("wires: rows 4-5 logical")
    v = [s for s in segments(page, horizontal=False)
         if rows[3] - 1 <= s[1] and s[2] <= rows[4] + 1 and s[2] - s[1] > 5]
    (ok if v and all(same(s[3], THICK) for s in v) else fail)(
        f"wires: \\qctrl connector between logical rows is logical width {[round(s[3], 2) for s in v]}")


def test_legacy_name(doc):
    log = (BUILD / "tests" / "legacy-name.log").read_text(errors="replace")
    loaded = [n for n in ("qecgadgets.sty", "qultikz.sty") if re.search(re.escape(n) + r"[\s)]", log)]
    (ok if len(loaded) == 2 else fail)(f"legacy-name: \\usepackage{{qecgadgets}} loads the shim and qultikz.sty {loaded}")
    page = doc[0]
    h = segments(page)
    rows, _ = wire_rows(h, 2)
    widths = [[s[3] for s in on_row(h, y)] for y in rows]
    good = len(rows) == 2 and all(same(w, THIN) for w in widths[0]) and all(same(w, THICK) for w in widths[1])
    (ok if good else fail)("legacy-name: physical and logical widths drawn through the shim")


def test_version_guard(doc):
    h = segments(doc[0])
    rows, _ = wire_rows(h, 2)
    widths = [[s[3] for s in on_row(h, y)] for y in rows]
    good = len(rows) == 2 and all(same(w, THIN) for w in widths[0]) and all(same(w, THICK) for w in widths[1])
    (ok if good else fail)("version-guard: hooks still active with a different quantikz date")


STUB_LABELS = {"syndrome", "syndrome set", "logical syndromes", "s", "herald", "Bell outcomes"}


def stub_label_spans(page):
    out = []
    for b in page.get_text("dict")["blocks"]:
        for line in b.get("lines", []):
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text in STUB_LABELS:
                out.append((text, ink_rect(line["bbox"])))
    return out


def ink_rect(bbox, half=2.5):
    """The text's horizontal extent and a band of +-half bp around its vertical centre.
    Span boxes come from font metrics, which differ between engines (LuaTeX/XeTeX report
    taller boxes for the same glyphs), so never compare their full height."""
    r = pymupdf_rect(bbox)
    yc = (r.y0 + r.y1) / 2
    return pymupdf_rect((r.x0, yc - half, r.x1, yc + half))


def pymupdf_rect(bbox):
    import pymupdf
    return pymupdf.Rect(bbox)


def is_mark(d):
    """v1.0 marks on a gadget: a badge (thin, small, rounded corners) or an outcome tag (thin,
    small, the five sides of TikZ's signal shape). Not gadgets."""
    if (d.get("width") or 0) > 0.45 or d["rect"].height > 10:
        return False
    items = d["items"]
    return any(it[0] == "c" for it in items) or sum(it[0] == "l" for it in items) == 5


def gadget_drawings(page):
    """Filled, stroked, opaque paths = gadget shapes (wires are unfilled, label boxes
    unstroked, \\qsite regions translucent, v1.0 badges and tags small and thin)."""
    return [d for d in page.get_drawings() if d.get("fill") is not None and d.get("color") is not None
            and (d.get("fill_opacity") is None or d["fill_opacity"] > 0.99) and not is_mark(d)]


def gadget_bodies(page):
    return [d["rect"] for d in gadget_drawings(page)]


def vertices(d):
    """Corner points of a path made of straight lines and curves."""
    pts = []
    for it in d["items"]:
        if it[0] in ("l", "c"):
            pts += [it[1], it[-1]]
    return pts


def sites(page):
    return [d for d in page.get_drawings() if d.get("fill") is not None
            and d.get("fill_opacity") is not None and d["fill_opacity"] < 0.99]


def row_ys(h, x_max, n):
    """y of the n wires that enter from the left (segments ending before x_max)."""
    ys = sorted({round(s[0] * 2) / 2 for s in h if s[2] <= x_max + 1})
    return ys if len(ys) == n else None


def right_of(h, y, x, tol=1.2):
    return [s for s in h if abs(s[0] - y) < tol and s[1] >= x - 1]


def is_classical(segs, y):
    """Two thin parallel lines, about +-0.85bp off the row, nothing on the row itself."""
    ys = {round(s[0] - y, 1) for s in segs}
    return bool(segs) and all(same(s[3], THIN) for s in segs) and len(ys) == 2 and all(abs(abs(d) - 0.85) < 0.3 for d in ys)


def test_measure(doc):
    page = doc[0]
    h = segments(page)
    ds = sorted((d for d in gadget_drawings(page) if any(it[0] == "c" for it in d["items"])), key=lambda d: d["rect"].y0)
    if len(ds) != 3:
        return fail(f"measure: expected 3 D shapes, found {len(ds)}")
    edge = []    # right end of each shape's straight part = the node's east side
    for i, d in enumerate(ds, 1):
        xl = max(p.x for it in d["items"] if it[0] == "l" for p in (it[1], it[2]))
        edge.append(xl)
        # PyMuPDF's rect reaches the Bezier control points; the half ellipse reaches 3/4 of that
        bulge = 0.75 * (d["rect"].x1 - xl)
        (ok if same(bulge, 2.5 * 72 / 25.4, 0.3) else fail)(f"measure {i}: round side bulges {bulge:.2f}bp (measure bulge 2.5mm)")
    ys = row_ys(h, min(d["rect"].x0 for d in ds), 4)
    if not ys:
        return fail("measure: could not find the four rows")
    (ok if all(same(s[3], THICK) for y in ys for s in h if abs(s[0] - y) < 0.3 and s[2] <= ds[0]["rect"].x0 + 1) else fail)(
        "measure: all rows logical before the measurements")
    (ok if is_classical(right_of(h, ys[0], edge[0]), ys[0]) else fail)("measure: row 1 classical after \\qmeasure")
    r2 = right_of(h, ys[1], edge[1], 0.3)
    (ok if r2 and all(same(s[3], THICK) for s in r2) else fail)("measure: row 2 (qec level out=1) stays logical")
    (ok if is_classical(right_of(h, ys[2], edge[2]), ys[2]) and is_classical(right_of(h, ys[3], edge[2]), ys[3]) else fail)(
        "measure: rows 3-4 classical after the 2-wire measurement")


def test_distill(doc):
    page = doc[0]
    h = segments(page)
    ds = sorted((d for d in gadget_drawings(page) if len(d["items"]) == 5), key=lambda d: d["rect"].y0)
    if len(ds) != 2:
        return fail(f"distill: expected 2 distillation shapes, found {len(ds)}")
    stubs = [s for s in segments(page, horizontal=False) if same(s[3], 2.49, 0.05)]
    for n, (d, keep_top) in enumerate(zip(ds, (True, False)), 1):
        r = d["rect"]
        pts = vertices(d)
        left = [p.y for p in pts if abs(p.x - r.x0) < 0.3]
        right = [p.y for p in pts if abs(p.x - r.x1) < 0.3]
        frac = (max(right) - min(right)) / (max(left) - min(left))
        (ok if 0.4 < frac < 0.6 else fail)(f"distill {n}: right edge spans the kept half ({frac:.2f} of the left edge)")
        ys = sorted({round(s[0] * 2) / 2 for s in h if s[2] <= r.x0 + 1 and r.y0 < s[0] < r.y1})
        if len(ys) != 4:
            fail(f"distill {n}: expected 4 input rows, found {len(ys)}")
            continue
        goes = [bool(right_of(h, y, r.x1, 0.3)) for y in ys]
        want = [True, True, False, False] if keep_top else [False, False, True, True]
        (ok if goes == want else fail)(f"distill {n}: kept rows continue, the others stop {goes}")
        mine = [s for s in stubs if r.x0 < s[0] < r.x1]
        down = mine and (mine[0][1] >= r.y1 - 1 if keep_top else mine[0][2] <= r.y0 + 1)
        (ok if down else fail)(f"distill {n}: herald stub points {'down' if keep_top else 'up'}")


def test_convert(doc):
    page = doc[0]
    ds = [d for d in gadget_drawings(page) if len(d["items"]) == 4]
    if len(ds) != 1:
        return fail(f"convert: expected 1 parallelogram, found {len(ds)}")
    it = ds[0]["items"]
    hz = [i for i in it if abs(i[1].y - i[2].y) < 0.05]
    sl = [i for i in it if abs(i[1].y - i[2].y) >= 0.05]
    good = len(hz) == 2 and len(sl) == 2
    if good:
        lens = [abs(i[1].x - i[2].x) for i in hz]
        dxs = [(i[2].x - i[1].x) / (i[2].y - i[1].y) for i in sl]
        offset = abs(min(hz[0][1].x, hz[0][2].x) - min(hz[1][1].x, hz[1][2].x))
        good = same(lens[0], lens[1], 0.1) and same(dxs[0], dxs[1], 0.01) and offset > 3
    (ok if good else fail)("convert: parallelogram (equal horizontal edges, parallel slanted sides)")
    text = page.get_text()
    (ok if "Steane" in text and "RM" in text and "\u2192" in text else fail)("convert: label reads Steane -> RM")
    h = segments(page)
    r = ds[0]["rect"]
    y = (r.y0 + r.y1) / 2
    w = [s[3] for s in h if abs(s[0] - y) < 0.3 and (s[2] <= r.x0 + 1 or s[1] >= r.x1 - 1)]
    (ok if w and all(same(x, THICK) for x in w) else fail)("convert: the wire stays logical on both sides")


def test_teleport(doc):
    page = doc[0]
    h = segments(page)
    cs = circles(page)
    ds = sorted((d for d in gadget_drawings(page) if len(d["items"]) == 6), key=lambda d: d["rect"].y0)
    if len(ds) != 2:
        return fail(f"teleport: expected 2 hexagons, found {len(ds)}")
    for n, d in enumerate(ds, 1):
        r = d["rect"]
        mine = [c for c in cs if r.contains(c)]
        xc = (r.x0 + r.x1) / 2
        ins = sorted((c for c in mine if c.x1 < xc), key=lambda c: c.y0)
        outs = [c for c in mine if c.x0 > xc]
        (ok if len(ins) == 3 and max(c.width for c in mine) - min(c.width for c in mine) < 0.3 else fail)(
            f"teleport {n}: three equal input port circles inside the hexagon")
        if len(ins) != 3:
            continue
        ys = [(c.y0 + c.y1) / 2 for c in ins]
        goes = [bool(right_of(h, y, r.x1 - 10, 0.3)) for y in ys]
        (ok if goes == [False, False, True] else fail)(f"teleport {n}: D and A stop, B continues {goes}")
        want = 1 if n == 2 else 0
        good = len(outs) == want and all(same((o.y0 + o.y1) / 2, ys[2], 0.3) for o in outs)
        (ok if good else fail)(f"teleport {n}: {want} output circle(s) on row B")


def test_network(doc):
    page = doc[0]
    h = segments(page)
    mm = 72 / 25.4
    words = page.get_text("words")
    arrows = sorted((d for d in gadget_drawings(page) if len(d["items"]) == 7), key=lambda d: d["rect"].y0)
    if len(arrows) != 2:
        return fail(f"network: expected 2 transmit arrows, found {len(arrows)}")
    for n, d in enumerate(arrows, 1):
        pts = vertices(d)
        tip = max(pts, key=lambda p: p.x)
        shaft = sorted({round(p.x, 1) for p in pts})[-2]
        top = min(p.y for p in pts)
        body_top = sorted({round(p.y, 1) for p in pts})[1]
        if n == 1:
            (ok if same(tip.x - shaft, 5 * mm, 0.3) and same(body_top - top, 7 * 0.996, 0.3) else fail)(
                f"network: arrow head {tip.x - shaft:.1f}bp long, {body_top - top:.1f}bp past the shaft (5mm, 7pt)")
            starts = [s for s in h if abs(s[0] - tip.y) < 0.3 and abs(s[1] - tip.x) < 0.5]
            under = [s for s in h if abs(s[0] - tip.y) < 0.3 and shaft - 0.5 < s[1] < tip.x - 0.5]
            (ok if starts and not under else fail)("network: one-wire arrow: the outgoing wire starts at the tip")
        else:
            ys = sorted({round(s[0], 1) for s in h if shaft - 0.5 < s[1] < tip.x and d["rect"].y0 < s[0] < d["rect"].y1})
            (ok if len(ys) == 2 else fail)(f"network: two-wire arrow: both outgoing wires start on the shaft {ys}")
    text = " ".join(w[4] for w in words)
    (ok if "to Bob" in text else fail)("network: transmit label reads 'to Bob'")
    allsites = sites(page)
    ymid = arrows[1]["rect"].y0 - 5
    d1 = sorted((d for d in allsites if d["rect"].y1 < ymid), key=lambda d: d["rect"].x0)
    d2 = sorted((d for d in allsites if d["rect"].y0 > ymid), key=lambda d: d["rect"].x0)
    if len(d1) != 2 or len(d2) != 2:
        return fail(f"network: expected 2 + 2 site regions, found {len(d1)} + {len(d2)}")
    blue, red = d1[0].get("fill"), d1[1].get("fill")
    (ok if blue[2] > 0.9 > blue[0] and red[0] > 0.9 > red[2] else fail)(f"network: site colours blue and red {blue} {red}")
    wires = [d for d in page.get_drawings() if d.get("fill") is None and d.get("color") is not None]
    under = all(st["seqno"] < min(w["seqno"] for w in wires if (w["rect"].y0 > ymid) == (st["rect"].y0 > ymid))
                for st in allsites)
    (ok if under else fail)("network: sites are drawn under every wire of their diagram")
    (ok if not d1[0]["rect"].intersects(d1[1]["rect"]) else fail)("network: diagram 1 sites do not overlap")
    gap = d2[1]["rect"].x0 - d2[0]["rect"].x1
    want = 0.5 * 72 / 2.54 - 4 * 0.996        # column sep 0.5cm minus 2 x site padding 2pt
    (ok if same(gap, want, 0.6) else fail)(f"network: neighbouring sites {gap:.1f}bp apart (column sep - 4pt = {want:.1f})")
    gates = sorted((r for r in gadget_bodies(page) if r.y0 > ymid and r.width < 30), key=lambda r: r.x0)
    green, orange = d2[0]["rect"], d2[1]["rect"]
    # green: the H gate is in its last column; orange: one column, the X gate
    pads = [green.x1 - gates[0].x1, gates[1].x0 - orange.x0, orange.x1 - gates[1].x1] if len(gates) == 2 else []
    (ok if pads and all(same(pd, 2 * 0.996, 0.4) for pd in pads) else fail)(
        f"network: sites are site padding (2pt) wider than their gates {[round(x, 1) for x in pads]}")
    boxes = [d for d in page.get_drawings() if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is None]
    (ok if not boxes else fail)(f"network: no opaque stub-label boxes ({len(boxes)} found)")
    for d, name in zip(d1, ("Alice", "Bob")):
        r = d["rect"]
        lab = [w for w in words if w[4] == name and w[3] <= r.y0 + 2 and r.x0 - 1 <= w[0] <= r.x0 + 15]
        (ok if lab else fail)(f"network: site '{name}' labelled above its top left corner")
    rep = [w for w in words if w[4] == "Repeater"]
    g = d2[0]["rect"]
    # (the box's top comes from font metrics and differs by engine; its bottom does not)
    good = rep and g.y1 + 3 < rep[0][3] < g.y1 + 12 and abs(rep[0][0] - g.x0) < 15
    (ok if good else fail)("network: qec site label=below puts the name under the region")


def check_stub_labels(name, doc):
    hits = []
    for page in doc:
        bodies = gadget_bodies(page)
        for text, r in stub_label_spans(page):
            inner = r + (1, 0, -1, 0)     # ignore glyph-box slack at the ends
            # (text wholly inside a gadget is one of its fields, e.g. a source's `herald')
            hits += [f"'{text}' at ({r.x0:.0f},{r.y0:.0f})" for b in bodies
                     if inner.intersects(b) and not b.contains(inner)]
    (ok if not hits else fail)(f"{name}: no stub label overlaps a gadget {hits}")


def test_gadgets(doc):
    check_stub_labels("gadgets", doc)


def test_stubs(doc):
    page = doc[0]
    stubs = sorted((s for s in segments(page, horizontal=False) if same(s[3], 2.49, 0.05)), key=lambda s: s[0])
    if len(stubs) != 4:
        return fail(f"stubs: expected 4 stubs, found {len(stubs)}")
    l2, l8, l4 = (s[2] - s[1] for s in stubs[:3])
    mm = 72 / 25.4
    (ok if same(l8 - l2, 6 * mm, 0.3) and same(l4 - l2, 2 * mm, 0.3) else fail)(
        f"stubs: qec stub length 2mm/8mm/default = {l2:.2f}/{l8:.2f}/{l4:.2f}bp (expect differences 6mm, 2mm)")
    labels = [r for t, r in stub_label_spans(page) if r.x0 > stubs[3][0] - 30]
    backs = [d["rect"] for d in page.get_drawings() if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is None]
    (ok if labels and any(b.contains(labels[0] + (0.5, 0, -0.5, 0)) for b in backs) else fail)(
        "stubs: stub label over a wire has a background box")


def test_level_out(doc):
    page = doc[0]
    h = segments(page)
    bodies = gadget_bodies(page)
    if len(bodies) != 3:
        return fail(f"level-out: expected 3 gadgets, found {len(bodies)}")
    ybot = max(b.y1 for b in bodies)
    rows, _ = wire_rows(h, 4, ymax=ybot + 5)
    if len(rows) != 4:
        return fail(f"level-out: expected 4 rows in diagram 1, found {len(rows)}")

    def kinds(y):
        """'P'/'L' per segment left and right of the gadget on this row, left to right."""
        body = next(b for b in bodies if b.y0 - 1 <= y <= b.y1 + 1)
        xc = (body.x0 + body.x1) / 2
        segs = sorted(on_row(h, y), key=lambda s: s[1])
        k = lambda ss: "".join("L" if same(s[3], THICK) else "P" if same(s[3], THIN) else "?" for s in ss)
        return k(s for s in segs if s[2] < xc), k(s for s in segs if s[1] > xc)

    expect = [("PP", "LLLL"), ("PP", "LLLL"), ("PP", "LLPP"), ("LL", "PPPP")]
    what = ["row 1 physical before the 2-wire encoder, logical after",
            "row 2 (runs after the encoder's cell) physical before, logical after",
            "row 3 logical after the encoder until \\setwiretype{q}, physical after it",
            "row 4 logical before qec level out=0, physical after"]
    for y, e, w in zip(rows, expect, what):
        got = kinds(y)
        (ok if got == e else fail)(f"level-out: {w} {got}")
    rows2, _ = wire_rows(h, 4, ymin=ybot + 20)
    w2 = [s[3] for y in rows2 for s in on_row(h, y)]
    (ok if len(rows2) == 4 and w2 and all(same(w, THIN) for w in w2) else fail)(
        "level-out: no pending level leaks into the next diagram")


def test_expand(doc):
    page = doc[0]
    frames = sorted((d for d in page.get_drawings()
                     if d.get("color") is not None and d.get("dashes") not in (None, "[] 0")),
                    key=lambda d: d["rect"].y0)
    if len(frames) != 2:
        return fail(f"expand: expected 2 dashed frames, found {len(frames)}")
    h = segments(page)
    words = {w[4]: pymupdf_rect(w[:4]) for w in page.get_text("words")}
    for n, (d, label, nrows) in enumerate(zip(frames, ("Rep-3", "Steane"), (3, 2)), 1):
        r = d["rect"]
        rows = {round(s[0]) for s in h if r.y0 < s[0] < r.y1 and s[1] < r.x1 and s[2] > r.x0}
        (ok if len(rows) == nrows else fail)(f"expand {n}: frame spans {nrows} rows (found {len(rows)})")
        t = words.get(label)
        good = t is not None and t.y0 > r.y1 and t.y0 - r.y1 < 15 and same((t.x0 + t.x1) / 2, (r.x0 + r.x1) / 2, 1.0)
        (ok if good else fail)(f"expand {n}: label '{label}' centred below the frame")
    red = frames[1].get("color")
    (ok if red and red[0] > 0.9 and red[1] < 0.1 else fail)(f"expand 2: user style applies on top (colour {red})")


BLACK, BLUE, RED = (0.0, 0.0, 0.0), (0.0, 0.0, 0.7), (1.0, 0.0, 0.0)


def colored_segments(page):
    """Horizontal stroked segments with their colour: (y, x0, x1, width, rgb)."""
    out = []
    for d in page.get_drawings():
        c = d.get("color")
        if c is None:
            continue
        for it in d["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.05 and abs(it[1].x - it[2].x) > 0.5:
                out.append(((it[1].y + it[2].y) / 2, min(it[1].x, it[2].x), max(it[1].x, it[2].x),
                            d.get("width") or 0, tuple(round(v, 2) for v in c)))
    return out


def test_level_colors(doc):
    page = doc[0]
    cs = colored_segments(page)
    h = [s[:4] for s in cs]
    body = gadget_bodies(page)[0]
    rows, _ = wire_rows(h, 5, ymax=body.y1 + 45)
    if len(rows) != 5:
        return fail(f"level-colors: expected 5 rows in diagram 1, found {len(rows)}")

    def seq(y, tol=0.6):
        return [s for s in sorted((s for s in cs if abs(s[0] - y) < tol), key=lambda s: s[1])]

    r1 = seq(rows[0])
    (ok if r1 and all(s[4] == BLACK for s in r1) else fail)("level-colors: row 1 (level 0 = black) black")
    r2 = seq(rows[1])
    cols = [s[4] for s in r2]
    switch = next((i for i, c in enumerate(cols) if c == RED), None)
    good = switch and all(c == BLUE for c in cols[:switch]) and all(c == RED for c in cols[switch:])
    (ok if good else fail)("level-colors: row 2 blue up to \\lvl{2}, red after it")
    slashes = [d for d in page.get_drawings() if d.get("color") is not None and len(d["items"]) == 1
               and d["items"][0][0] == "l" and abs(d["items"][0][1].y - d["items"][0][2].y) > 3
               and abs(d["items"][0][1].x - d["items"][0][2].x) < 3 and abs((d["rect"].y0 + d["rect"].y1) / 2 - rows[1]) < 1]
    sc = sorted(tuple(round(v, 2) for v in d["color"]) for d in slashes)
    (ok if sc == [BLUE] * 4 + [RED] * 4 else fail)(f"level-colors: row 2 marker slashes tinted {sc}")
    r3 = seq(rows[2])
    (ok if r3 and all(s[4] == BLACK and same(s[3], THICK) for s in r3) else fail)(
        "level-colors: row 3 (\\setwiretype{l}, no level) logical and black")
    r4 = [s for s in seq(rows[3]) if s[1] >= body.x1 - 1]
    (ok if r4 and all(s[4] == BLUE for s in r4) else fail)("level-colors: row 4 blue after qec level out=1")
    r5 = seq(rows[4], 1.2)    # the classical double line sits +-0.85bp off the row
    blue = [s for s in r5 if s[4] == BLUE]
    after = [s for s in r5 if blue and s[1] >= max(b[2] for b in blue) - 0.5]
    (ok if blue and after and all(s[4] == BLACK for s in after) else fail)(
        "level-colors: row 5 blue, then the classical wire black")
    rest = [s for s in cs if s[0] > body.y1 + 45 and s[4] != BLACK]
    (ok if not rest else fail)("level-colors: level colors={} switches colouring off")


def spans(page):
    return [sp for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for sp in l["spans"]]


def chain_parts(page):
    """Node boxes, solid links, dotted horizontals and the C_i labels of a \\qchain picture."""
    dr = page.get_drawings()
    boxes = sorted((d["rect"] for d in dr if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is not None),
                   key=lambda r: r.x0)
    links, dots = [], []
    for d in dr:
        if d.get("color") is None:
            continue
        dotted = d.get("dashes") not in (None, "[] 0")
        for it in d["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.05 and abs(it[1].x - it[2].x) > 1:
                (dots if dotted else links).append((it[1].y, min(it[1].x, it[2].x), max(it[1].x, it[2].x)))
    sp = spans(page)
    cs = [x for x in sp if x["text"].strip() == "C"]
    subs = [x for x in sp if x["text"].strip().isdigit() and x["size"] < 9]
    labels = []
    for c in cs:
        cb = pymupdf_rect(c["bbox"])
        best = min(subs, key=lambda x: abs(x["bbox"][0] - cb.x1) + abs(x["bbox"][1] - cb.y0))
        labels.append((int(best["text"]), (cb.x0 + best["bbox"][2]) / 2, (cb.y0 + cb.y1) / 2))
    return boxes, links, dots, labels


def test_chain(doc):
    mids = lambda xs: [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    # page 1: CCC on 3R
    boxes, links, dots, labels = chain_parts(doc[0])
    xs = [(b.x0 + b.x1) / 2 for b in boxes]
    ys = {round((b.y0 + b.y1) / 2, 1) for b in boxes}
    (ok if len(boxes) == 5 and len(ys) == 1 else fail)(f"chain CCC: 5 node boxes in a row ({len(boxes)})")
    (ok if len(links) == 4 else fail)(f"chain CCC: 4 solid links ({len(links)})")
    levels = sorted({round(y, 1) for y, _, _ in dots})
    per = [sorted((x0, x1) for y, x0, x1 in dots if round(y, 1) == lv) for lv in levels]
    good = len(levels) == 2 and len(per[0]) == 2 and len(per[1]) == 1
    if good:
        good = (same(per[0][0][0], xs[0], 0.5) and same(per[0][0][1], xs[2], 0.5) and same(per[0][1][1], xs[4], 0.5)
                and same(per[1][0][0], xs[0], 0.5) and same(per[1][0][1], xs[4], 0.5))
    (ok if good else fail)("chain CCC: dotted brackets A-R2, R2-B (level 2) and A-B (level 3)")
    bottom = max(b.y1 for b in boxes)
    l1 = [l for l in labels if l[0] == 1]
    l2 = sorted((l for l in labels if l[0] == 2), key=lambda l: l[1])
    l3 = [l for l in labels if l[0] == 3]
    good = (len(l1) == 4 and all(any(same(x, m, 2) for x, m in [(l[1], m)]) for l, m in zip(sorted(l1, key=lambda l: l[1]), mids(xs)))
            and all(l[2] > bottom for l in l1))
    (ok if good else fail)("chain CCC: C_1 under each link, below the boxes")
    good = (len(l2) == 2 and same(l2[0][1], (xs[0] + xs[2]) / 2, 2) and same(l2[1][1], (xs[2] + xs[4]) / 2, 2)
            and len(l3) == 1 and same(l3[0][1], (xs[0] + xs[4]) / 2, 2)
            and max(l[2] for l in l1) < min(l[2] for l in l2) < levels[0] < l3[0][2] < levels[1])
    (ok if good else fail)("chain CCC: C_2 centred on the level-2 spans, C_3 on A-B, each level lower")
    # page 2: 3XX on 3R
    boxes, links, dots, labels = chain_parts(doc[1])
    xs = [(b.x0 + b.x1) / 2 for b in boxes]
    stacks = []
    for m in mids(xs):
        col = sorted((l for l in labels if same(l[1], m, 2)), key=lambda l: l[2])
        stacks.append([l[0] for l in col])
    (ok if stacks == [[1, 2, 3]] * 4 and len(labels) == 12 else fail)(f"chain 3XX: C_1, C_2, C_3 stacked under every link {stacks}")
    levels = sorted({round(y, 1) for y, _, _ in dots})
    counts = [sum(1 for y, _, _ in dots if round(y, 1) == lv) for lv in levels]
    (ok if counts == [2, 1] else fail)(f"chain 3XX: unlabelled brackets for the two X levels {counts}")
    # page 3: 1R, 2C, labels = codes
    words = doc[2].get_text("words")
    boxes, links, dots, _ = chain_parts(doc[2])
    xs = [(b.x0 + b.x1) / 2 for b in boxes]
    w = lambda t: sorted((x for x in words if x[4] == t), key=lambda x: x[0])
    a, b, c = w("913"), w("[[9,2,3]]"), w("933")
    good = (len(a) == 2 and len(b) == 2 and len(c) == 1 and all(p[3] <= q[1] + 1 for p, q in zip(a, b))
            and same((c[0][0] + c[0][2]) / 2, (xs[0] + xs[2]) / 2, 2) and c[0][1] > max(q[3] for q in b))
    (ok if good else fail)("chain codes: 913 over [[9,2,3]] under both links, 933 on the A-B bracket")
    # page 4: 0R with node names
    words = [x[4] for x in doc[3].get_text("words")]
    boxes, links, dots, _ = chain_parts(doc[3])
    (ok if "Alice" in words and "Bob" in words and len(links) == 1 and not dots else fail)(
        "chain 0R: node names Alice and Bob, one link, no bracket")


def chain_shapes(page):
    """Node boxes (plain rectangles), round boxes (rounds=box) and swap markers of a \\qchain
    picture: every white-filled outline, split by whether it has curved segments and its size."""
    nodes, rounds, swaps = [], [], []
    for d in page.get_drawings():
        if d.get("fill") != (1.0, 1.0, 1.0):
            continue
        curved = any(it[0] == "c" for it in d["items"])
        r = d["rect"]
        if curved and r.width < 9 and r.height < 9:
            swaps.append(r)       # the marker's disc (its outline and cross are drawn apart)
        elif d.get("color") != (0.0, 0.0, 0.0):
            continue
        elif not curved:
            nodes.append(r)
        else:
            rounds.append(r)
    key = lambda r: (round(r.y0, 1), r.x0)
    return sorted(nodes, key=lambda r: r.x0), sorted(rounds, key=key), sorted(swaps, key=key)


def chain_levels(dots):
    """Dotted horizontals grouped by depth: [(y, [(x0, x1), ...]), ...], top to bottom."""
    ys = sorted({round(y, 1) for y, _, _ in dots})
    return [(y, sorted((x0, x1) for yy, x0, x1 in dots if round(yy, 1) == y)) for y in ys]


def test_chain_more(doc):
    """Pages 5-8 of tests/chain.tex: rounds=box, order=sequential and swaps."""
    mids = lambda xs: [(a + b) / 2 for a, b in zip(xs, xs[1:])]
    # page 5: rounds=box
    nodes, rounds, _ = chain_shapes(doc[4])
    _, _, _, labels = chain_parts(doc[4])
    xs = [(b.x0 + b.x1) / 2 for b in nodes]
    inside = all(any(r.x0 < l[1] < r.x1 and r.y0 < l[2] < r.y1 for r in rounds) for l in labels)
    below = all(r.y0 > max(n.y1 for n in nodes) for r in rounds)
    (ok if len(nodes) == 5 and len(rounds) == 7 and len(labels) == 7 and inside and below else fail)(
        f"chain rounds=box: 7 round boxes, one around each C_i, below the 5 nodes ({len(rounds)}, {len(nodes)})")
    # page 6: order=sequential, 1101 on 3R
    nodes, _, _ = chain_shapes(doc[5])
    _, links, dots, labels = chain_parts(doc[5])
    xs = [(b.x0 + b.x1) / 2 for b in nodes]
    lv = chain_levels(dots)
    good = (len(nodes) == 5 and len(lv) == 3 and all(len(spn) == 1 for _, spn in lv)
            and all(same(spn[0][0], xs[0], 0.5) for _, spn in lv)
            and [round(spn[0][1], 0) for _, spn in lv] == [round(xs[2], 0), round(xs[3], 0), round(xs[4], 0)])
    (ok if good else fail)("chain sequential: brackets A-R2, A-R3, A-B, each lower than the last")
    c1 = sorted(l[1] for l in labels if l[0] == 1)
    c2 = [l for l in labels if l[0] == 2]
    c3 = [l for l in labels if l[0] == 3]
    want2 = [(xs[0] + xs[2]) / 2, (xs[2] + xs[3]) / 2, (xs[3] + xs[4]) / 2]
    good = (len(c1) == 4 and all(same(a, b, 2) for a, b in zip(c1, mids(xs)))
            and len(c2) == 3 and all(same(l[1], w, 2) for l, w in zip(sorted(c2, key=lambda l: l[1]), want2))
            and len({round(l[2], 0) for l in c2}) == 1 and lv[0][0] > c2[0][2]
            and len(c3) == 1 and same(c3[0][1], (xs[0] + xs[4]) / 2, 2) and lv[1][0] < c3[0][2] < lv[2][0]
            and len(labels) == 8)
    (ok if good else fail)("chain sequential: C_2 on A-R2 and under links 3 and 4 (one row), A-R3 blank, C_3 on A-B")
    # page 7: swaps on the tree
    nodes, _, swaps = chain_shapes(doc[6])
    _, _, dots, _ = chain_parts(doc[6])
    xs = [(b.x0 + b.x1) / 2 for b in nodes]
    lv = chain_levels(dots)
    at = [((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2) for r in swaps]
    want = [(xs[1], lv[0][0]), (xs[3], lv[0][0]), (xs[2], lv[1][0])]
    good = len(at) == 3 and all(any(same(a[0], w[0], 0.6) and same(a[1], w[1], 0.6) for a in at) for w in want)
    (ok if good else fail)(f"chain swaps: markers under R_1 and R_3 (level 2) and R_2 (level 3) {len(at)}")
    # page 8: sequential with 2 repeaters, swaps
    nodes, _, swaps = chain_shapes(doc[7])
    _, _, dots, _ = chain_parts(doc[7])
    xs = [(b.x0 + b.x1) / 2 for b in nodes]
    lv = chain_levels(dots)
    at = sorted(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2) for r in swaps)
    good = (len(nodes) == 4 and len(lv) == 2 and len(at) == 2 and same(at[0][0], xs[1], 0.6) and same(at[0][1], lv[0][0], 0.6)
            and same(at[1][0], xs[2], 0.6) and same(at[1][1], lv[1][0], 0.6))
    (ok if good else fail)("chain sequential 2R: any n_R; swap markers under R_1 (level 2) and R_2 (level 3)")
    # page 9: level labels
    nodes, _, _ = chain_shapes(doc[8])
    _, _, dots, _ = chain_parts(doc[8])
    lv = chain_levels(dots)
    words = doc[8].get_text("words")
    lab = {}
    for i, w in enumerate(words):
        if w[4] == "level" and i + 1 < len(words):
            lab[words[i + 1][4]] = ((w[1] + w[3]) / 2, w[0])
    right = max(n.x1 for n in nodes)
    good = (set(lab) == {"1", "2", "3"} and all(x > right - 0.5 for _, x in lab.values())
            and same(lab["1"][0], (nodes[0].y0 + nodes[0].y1) / 2, 2)
            and same(lab["2"][0], lv[0][0], 2.5) and same(lab["3"][0], lv[1][0], 2.5))
    (ok if good else fail)("chain level labels: level 1 on the link row, levels 2 and 3 on their brackets, right of B")


def test_composite(doc):
    """tests/composite.tex: the rounded, doubled outline; centred text; wires on its edges; levels."""
    for i, page in enumerate(doc):
        dr = page.get_drawings()
        outer = [d for d in dr if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") == (0.0, 0.0, 0.0)
                 and any(it[0] == "c" for it in d["items"])]
        inner = [d for d in dr if d.get("fill") is None and d.get("color") == (1.0, 1.0, 1.0)
                 and any(it[0] == "c" for it in d["items"])]
        good = (len(outer) == 1 and len(inner) == 1 and outer[0]["width"] > inner[0]["width"] + 1
                and all(same(a, b, 0.2) for a, b in zip(outer[0]["rect"], inner[0]["rect"])))
        (ok if good else fail)(f"composite p{i + 1}: one rounded box with a doubled outline")
        if not good:
            continue
        box = outer[0]["rect"]
        h = [d for d in dr if d.get("color") == (0.0, 0.0, 0.0) and len(d["items"]) == 1 and d["items"][0][0] == "l"
             and abs(d["items"][0][1].y - d["items"][0][2].y) < 0.05 and abs(d["items"][0][1].x - d["items"][0][2].x) > 3]
        left = [d for d in h if box.x0 - 1 < max(d["items"][0][1].x, d["items"][0][2].x) < box.x0 + 8]
        right = [d for d in h if box.x1 - 8 < min(d["items"][0][1].x, d["items"][0][2].x) < box.x1 + 1]
        cx = (box.x0 + box.x1) / 2
        words = page.get_text("words")
        if i == 0:
            name = [w for w in words if w[4] == "D913"]
            det = [w for w in words if w[4] == "FT,"]
            good = (len(left) == 2 and len(right) == 2 and all(same(d["width"], 0.8, 0.1) for d in left)
                    and all(d["width"] > 1.4 for d in right))
            (ok if good else fail)("composite p1: both rows end on its edges; physical in, logical out (qec level out=1)")
            good = (name and det and box.x0 < name[0][0] and name[0][2] < box.x1 and (name[0][1] + name[0][3]) / 2 + 3 < (det[0][1] + det[0][3]) / 2
                    and abs((name[0][0] + name[0][2]) / 2 - cx) < 6 and abs((det[0][0] + words[[w[4] for w in words].index("FT,") + 1][2]) / 2 - cx) < 3)
            (ok if good else fail)("composite p1: name over detail, centred in the box")
            stub = [d for d in dr if d.get("rect").y0 >= box.y1 - 0.5 and box.x0 < d["rect"].x0 < box.x1 and d["rect"].height > 3]
            (ok if not stub else fail)("composite p1: no classical stub by default")
        else:
            good = len(left) == 1 and len(right) == 1 and left[0]["width"] > 1.4 and right[0]["width"] > 1.4
            (ok if good else fail)("composite p2: a level-1 wire on both sides of a one-wire composite")
            stub = [d for d in dr if d["rect"].y0 >= box.y1 - 0.5 and box.x0 < d["rect"].x0 < box.x1 and d["rect"].height > 3]
            (ok if stub and any(w[4] == "herald" for w in words) else fail)("composite p2: qec out={herald} gives a stub below the box")


def classical_verticals(page):
    """Pairs of thin vertical lines about 1.7bp apart with the same span: classical wires."""
    v = [s for s in segments(page, horizontal=False) if same(s[3], THIN)]
    pairs = []
    for i, a in enumerate(v):
        for b in v[i + 1:]:
            if 1.0 < abs(a[0] - b[0]) < 2.5 and same(a[1], b[1], 0.3) and same(a[2], b[2], 0.3):
                pairs.append(((a[0] + b[0]) / 2, a[1], a[2]))
    return pairs


def test_repeater(doc):
    page = doc[0]
    h = segments(page)
    words = page.get_text("words")
    bands = sorted(sites(page), key=lambda d: d["rect"].y0)
    # rows from the R=0 markers that start every row (see protocol_structure)
    rows = sorted((x[1] + x[3]) / 2 for x in sorted((x for x in words if x[4] == "R=0"), key=lambda x: x[0])[:4])
    if len(bands) != 3 or len(rows) != 4:
        return fail(f"repeater: expected 3 node bands and 4 rows, found {len(bands)} and {len(rows)}")
    br = [d["rect"] for d in bands]
    good = all(a.y1 < b.y0 for a, b in zip(br, br[1:]))
    good = good and br[0].y0 < rows[0] < br[0].y1 and br[1].y0 < rows[1] < rows[2] < br[1].y1 and br[2].y0 < rows[3] < br[2].y1
    (ok if good else fail)("repeater: node bands A, R, B tile the rows without overlapping (R covers both registers)")
    names = [next((x for x in words if x[4] == n and x[2] < r.x0 and r.y0 < (x[1] + x[3]) / 2 < r.y1), None)
             for n, r in zip(("A", "R", "B"), br)]
    (ok if all(names) else fail)("repeater: each node's name sits left of its band")
    wires = [d["seqno"] for d in page.get_drawings() if d.get("fill") is None and d.get("color") is not None]
    (ok if max(d["seqno"] for d in bands) < min(wires) else fail)("repeater: node bands are drawn under every wire")
    snakes = [d["rect"] for d in page.get_drawings() if sum(1 for it in d["items"] if it[0] == "c") >= 4
              and d.get("fill") is None and d["rect"].width > 3 * d["rect"].height]   # not the port circles
    sy = []                                                       # (a decorated path can come as two)
    for y in sorted((r.y0 + r.y1) / 2 for r in snakes):
        if not sy or y - sy[-1] > 0.5:
            sy.append(y)
    sy = [round(y, 1) for y in sy]
    (ok if len(sy) == 2 and same(sy[0], rows[1], 0.6) and same(sy[1], rows[2], 0.6) else fail)(
        f"repeater: a channel marker on each receiving row (R[1], R[2]) and nowhere else {sy}")
    cv = sorted(classical_verticals(page), key=lambda c: c[1])
    good = len(cv) == 2 and cv[0][1] < rows[1] and rows[0] < cv[0][2] and cv[1][1] < rows[3] and rows[2] < cv[1][2]
    good = good and cv[0][2] < rows[1] + 1 and cv[1][1] > rows[2] - 1
    (ok if good else fail)(f"repeater: routed syndromes A -> R[1] and B -> R[2] (classical wires) {len(cv)}")
    stubs = [s for s in segments(page, horizontal=False) if same(s[3], 2.49, 0.05)]
    (ok if not stubs else fail)(f"repeater: no classical stub anywhere ({len(stubs)} found)")
    cs = circles(page)
    box = next((d["rect"] for d in page.get_drawings() if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is not None
                and sum(1 for c in cs if d["rect"].contains(c)) == 2), None)
    if box is None:
        return fail("repeater: no \\qrswap box with two ports found")
    good = box.y0 < rows[1] < rows[2] < box.y1 and not (box.y0 < rows[0] < box.y1) and not (box.y0 < rows[3] < box.y1)
    (ok if good else fail)("repeater: \\qrswap covers exactly R[1] and R[2]")
    goes = [bool([s for s in on_row(h, y) if s[2] > box.x1 + 1]) for y in rows]
    (ok if goes == [True, False, False, True] else fail)(f"repeater: R[1] and R[2] stop at the swap, A and B go on {goes}")
    ws = [x[4] for x in words]
    (ok if ws.count("\u00d781") == 4 and ws.count("\u00d79") == 6 else fail)(
        f"repeater: counts read x81 (4) and x9 (6): {ws.count(chr(215) + '81')}, {ws.count(chr(215) + '9')}")


def test_compact(doc):
    words = doc[0].get_text("words")
    encs = sorted((w[1] + w[3]) / 2 for w in words if w[4] == "Enc")
    if len(encs) != 3:
        return fail(f"compact: expected 3 encoders (one per diagram), found {len(encs)}")
    cut = [(encs[0] + encs[1]) / 2, (encs[1] + encs[2]) / 2]
    part = lambda w: 0 if (w[1] + w[3]) / 2 < cut[0] else (1 if (w[1] + w[3]) / 2 < cut[1] else 2)
    d = [[w[4] for w in words if part(w) == k] for k in range(3)]
    t = " ".join(d[0])
    good = ("R" in d[0] and "R\u22121" in d[0] and "R=2" in d[0] and "\u00d79" in d[0]
            and "R=R" not in t and d[0].count("r") >= 2 and "r=r" not in t)
    (ok if good else fail)(f"compact: symbolic levels and r print as written, numeric as R=2, r=3 ({d[0]})")
    rnum = lambda ws: any(x.startswith("r=") for x in ws)   # (PyMuPDF may split r=3 in two)
    (ok if rnum(d[0]) else fail)("compact: numeric r reads r=3")
    gone = [x for x in d[1] if x.startswith("r=") or x in ("val:", "type:", "rounds:", "Shor", "\u00d79", "detail")]
    names = all(x in d[1] for x in ("cat", "Enc", "XZZXI", "Dec", "Round"))
    (ok if not gone and names else fail)(f"compact: names kept, fields/notes/counts dropped (left: {gone})")
    back = all(x in d[2] for x in ("rounds:", "\u00d79")) and rnum(d[2])
    (ok if back else fail)(f"compact=false: fields, notes and counts are back ({d[2]})")


def test_background(doc):
    page = doc[0]
    dr = page.get_drawings()
    full = [i for i, x in enumerate(dr) if x.get("fill") == (1.0, 1.0, 1.0)
            and same(x["rect"].x0, page.rect.x0, 0.5) and same(x["rect"].y0, page.rect.y0, 0.5)
            and same(x["rect"].x1, page.rect.x1, 0.5) and same(x["rect"].y1, page.rect.y1, 0.5)]
    stroked = [i for i, x in enumerate(dr) if x.get("color") is not None]
    good = bool(full) and stroked and full[0] < min(stroked)
    (ok if good else fail)("background: a white rectangle covers the page, under every stroke")


def test_cfg(doc):
    words = [w[4] for w in doc[0].get_text("words")]
    (ok if words == ["L1"] else fail)(f"cfg: qultikz.cfg's level format applied ({words})")
    log = (BUILD / "tests" / "cfg.log").read_text(errors="replace")
    (ok if "Read the local settings in qultikz.cfg" in log else fail)("cfg: the log reports qultikz.cfg was read")


def hatch_pixels(page, rect, dpi=144):
    """Pixels of the ideal hatch (\\qecset{ideal color}, default black!30 = grey 0.7) inside
    rect. Rendered without anti-aliasing, so black text and outlines stay black and only the
    pattern is grey; engine-independent (the pattern's PDF code differs between drivers)."""
    import pymupdf
    pymupdf.TOOLS.set_aa_level(0)
    try:
        s = page.get_pixmap(dpi=dpi, clip=rect, alpha=False).samples
    finally:
        pymupdf.TOOLS.set_aa_level(8)
    return sum(1 for i in range(0, len(s), 3) if s[i] == s[i + 1] == s[i + 2] and 160 <= s[i] <= 200)


def words_text(page):
    return "".join(page.get_text().split())


def test_tdecode(doc):
    """tests/tdecode.tex: \\qtdecode, the one-row hexagon; qec ideal hatches it; the level stays."""
    page = doc[0]
    h = segments(page)
    hexes = sorted((d for d in gadget_drawings(page) if len(d["items"]) == 6), key=lambda d: d["rect"].y0)
    if len(hexes) != 3:
        return fail(f"tdecode: expected 3 hexagons, found {len(hexes)}")
    for n, d in enumerate(hexes, 1):
        r = d["rect"]
        after = [s for s in h if s[1] >= r.x1 - 1 and r.y0 < s[0] < r.y1]
        (ok if after and all(same(s[3], THICK) for s in after) else fail)(
            f"tdecode {n}: the wire after the hexagon is logical (the level stays)")
    hatch = [hatch_pixels(page, d["rect"] + (2, 2, -2, -2)) for d in hexes]
    (ok if hatch[0] == 0 and hatch[1] > 200 and hatch[2] == 0 else fail)(
        f"tdecode: only the qec ideal hexagon is hatched, inside its outline ({hatch})")
    stubs = sorted(r.y0 for t, r in stub_label_spans(page) if t == "Bell outcomes")
    good = len(stubs) == 2 and hexes[0]["rect"].y1 < stubs[0] < hexes[1]["rect"].y0 and stubs[1] > hexes[2]["rect"].y1
    (ok if good else fail)("tdecode: `Bell outcomes' stubs under diagrams 1 and 3, none under 2")
    t = words_text(page)
    (ok if "r=3" in t and "teleport" in t else fail)("tdecode: corner note r=3 and the name")
    rs = [w for w in page.get_text("words") if w[4] == "r" and w[1] > hexes[2]["rect"].y0]
    (ok if len(rs) == 1 else fail)("tdecode: symbolic r printed as written on the two-row decoder")


def test_postselect(doc):
    """tests/postselect.tex: extraction trapezoid without the doubled edge, herald stub, notes."""
    page = doc[0]
    h = segments(page)
    traps = sorted((d for d in gadget_drawings(page) if len(d["items"]) == 4 and all(it[0] == "l" for it in d["items"])),
                   key=lambda d: d["rect"].y0)
    if len(traps) != 2:
        return fail(f"postselect: expected 2 trapezoids, found {len(traps)}")
    for n, d in enumerate(traps, 1):
        r = d["rect"]
        hl = sorted((it for it in d["items"] if abs(it[1].y - it[2].y) < 0.05), key=lambda it: it[1].y)
        top, bot = abs(hl[0][2].x - hl[0][1].x), abs(hl[-1][2].x - hl[-1][1].x)
        (ok if (top > bot + 4) == (n == 1) and (bot > top + 4) == (n == 2) else fail)(
            f"postselect {n}: wide side {'on top' if n == 1 else 'at the bottom (qec flip)'}")
        inner = [s for s in h if r.y0 + 1 < s[0] < r.y1 - 1 and s[1] > r.x0 - 1 and s[2] < r.x1 + 1]
        (ok if not inner else fail)(f"postselect {n}: no second line along the wide edge")
        after = [s for s in h if s[1] >= r.x1 - 1 and r.y0 < s[0] < r.y1]
        (ok if after and all(same(s[3], THICK) for s in after) else fail)(f"postselect {n}: the level stays")
    her = sorted(r.y0 for t, r in stub_label_spans(page) if t == "herald")
    good = len(her) == 2 and her[0] > traps[0]["rect"].y1 and her[1] < traps[1]["rect"].y0
    (ok if good else fail)("postselect: herald stubs below (and above with qec flip)")
    ws = page.get_text("words")
    name = [w for w in ws if w[4] == "post-select" and w[1] < traps[0]["rect"].y1]
    t913 = [w for w in ws if w[4] == "913" and w[1] < traps[0]["rect"].y1]
    r3 = [w for w in ws if w[4].startswith("r") and w[1] < traps[0]["rect"].y1 and w[0] > traps[0]["rect"].x0]
    good = len(name) == 1 and len(t913) == 1 and r3 and t913[0][2] < name[0][0] and name[0][2] < min(w[0] for w in r3)
    (ok if good else fail)("postselect: name between the type (left) and r=3 (right), clear of both")
    (ok if "r=3" in words_text(page) else fail)("postselect: r reads r=3")


def test_ideal(doc):
    """tests/ideal.tex: qec ideal on every shape; \\qideal bands."""
    page = doc[0]
    bodies = [d["rect"] for d in gadget_drawings(page) if d["rect"].width > 8]
    hatched = [r for r in bodies if hatch_pixels(page, r + (2, 2, -2, -2)) > 30]
    (ok if len(hatched) == 8 else fail)(f"ideal: 8 gadgets with qec ideal, each hatched inside ({len(hatched)} of {len(bodies)})")
    names = {w[4] for w in page.get_text("words")}
    (ok if {"cat", "Enc", "XZZXI", "Dec", "X", "Box", "Dist"} <= names else fail)("ideal: the gadgets' names are kept")
    page = doc[1]
    dr = page.get_drawings()
    grey = [d for d in dr if d.get("color") and all(abs(c - 0.7) < 0.02 for c in d["color"]) and d["rect"].width > 30]
    if len(grey) != 2:
        return fail(f"ideal: expected 2 \\qideal bands (grey outlines), found {len(grey)}")
    band = min(grey, key=lambda d: d["rect"].x0)["rect"]
    (ok if hatch_pixels(page, band + (3, 3, -3, -3)) > 200 else fail)("ideal: the band is hatched")
    wires = [i for i, d in enumerate(dr) if d.get("color") == (0.0, 0.0, 0.0) and d.get("fill") is None]
    first = dr.index(min(grey, key=lambda d: d["rect"].x0))
    (ok if wires and first < min(wires) else fail)("ideal: the band is drawn under the wires")
    lab = [w for w in page.get_text("words") if w[4] == "ideal"]
    good = len(lab) == 1 and same(lab[0][0], band.x0, 4) and lab[0][3] < band.y0 + 1
    (ok if good else fail)("ideal: label `ideal' above the band's top left corner, one label only")
    other = max(grey, key=lambda d: d["rect"].x0)["rect"]
    (ok if other.height < 0.7 * band.height and other.y0 > band.y0 + 10 else fail)(
        "ideal: a second, unlabelled band on row 2 only")


def diamonds(page):
    out = []
    for d in page.get_drawings():
        if d.get("fill") is None or d.get("color") is None or len(d["items"]) != 4:
            continue
        r = d["rect"]
        if 4 < r.width < 12 and same(r.width, r.height, 0.3):
            pts = vertices(d)
            xc, yc = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            if any(same(p.x, xc, 0.3) and same(p.y, r.y0, 0.3) for p in pts):   # a corner on top: diamond
                out.append(r)
    return sorted(out, key=lambda r: r.y0)


def test_evaluate(doc):
    """tests/evaluate.tex: \\qevaluate's diamonds, dotted line, label; wires run on."""
    for n, page in enumerate(doc, 1):
        ds = diamonds(page)
        rows = (0, 3) if n == 1 else (0, 2)
        h = segments(page)
        ys = sorted({round(s[0] * 2) / 2 for s in h if s[2] - s[1] > 5})
        if len(ds) != 2 or len(ys) < rows[1] + 1:
            fail(f"evaluate {n}: expected 2 diamonds, found {len(ds)} (rows {ys})")
            continue
        a, b = ds
        xc = (a.x0 + a.x1) / 2
        good = same(xc, (b.x0 + b.x1) / 2, 0.3) and same(a.width, b.width, 0.3)
        good = good and same((a.y0 + a.y1) / 2, ys[rows[0]], 0.8) and same((b.y0 + b.y1) / 2, ys[rows[1]], 0.8)
        (ok if good else fail)(f"evaluate {n}: two equal diamonds, same column, on rows {rows[0] + 1} and {rows[1] + 1}")
        dots = [d for d in page.get_drawings() if d.get("dashes") not in (None, "[] 0") and d.get("color") is not None
                and d["rect"].width < 1 and d["rect"].height > 10]
        good = len(dots) == 1 and same(dots[0]["rect"].x0, xc, 0.5) and same(dots[0]["rect"].y0, (a.y0 + a.y1) / 2, 0.8) \
            and same(dots[0]["rect"].y1, (b.y0 + b.y1) / 2, 0.8)
        (ok if good else fail)(f"evaluate {n}: a dotted line between the diamonds' centres")
        through = []
        for y in ys[: rows[1] + 1]:
            row = on_row(h, y)
            through.append(any(s[1] < xc - 4 and s[2] >= xc - 4.5 for s in row) and any(s[2] > xc + 4 and s[1] <= xc + 4.5 for s in row))
        (ok if all(through) else fail)(f"evaluate {n}: every row's wire runs on past the column {through}")
        lab = [w for w in page.get_text("words") if w[4].startswith("F")]
        good = len(lab) == 1 and same((lab[0][0] + lab[0][2]) / 2, xc, 4) and lab[0][3] < a.y0 + 2
        (ok if good else fail)(f"evaluate {n}: the label above the upper diamond")
        if n == 1:
            # (v1.0: level 3 is 3.6pt wide, no longer the 1.6pt of every logical wire; so the
            # row keeps the width it has left of the diamond)
            right = [s for s in on_row(h, ys[0]) if s[1] >= a.x1 - 1]
            left = [s for s in on_row(h, ys[0]) if s[2] <= a.x0 + 1]
            good = right and left and all(same(s[3], left[0][3]) for s in right) and left[0][3] > THICK - TOL
            (ok if good else fail)("evaluate 1: row 1 stays logical after it (same width as before)")


def protocol_structure(page):
    """Rows, encoders, decoders, swaps and routed syndrome spans of a chain circuit (v1.0 look:
    level numbers on the wires, routed arrows; the v0.14 version read R=0 markers, `rounds:'
    fields and classical wire pairs)."""
    h = segments(page)
    words = page.get_text("words")
    # the legend under the circuit (C4's rule) starts with `gadget view': read only what is above it
    view = [x for x in words if x[4] == "view"]
    y_leg = view[0][1] - 4 if view else float("inf")
    legend = [x for x in words if x[1] > y_leg]
    words = [x for x in words if x[3] < y_leg]
    h = [x for x in h if x[0] < y_leg]
    # every register row starts with a level-0 tag just above its wire: the row is the
    # nearest wire below the tag (wire_rows would also pick up the decoders' edges)
    r0 = sorted((x for x in words if x[4] == "0"), key=lambda x: x[0])[:8]
    rows = []
    for x in r0:
        below = [s[0] for s in h if (x[1] + x[3]) / 2 < s[0] < x[3] + 8 and s[1] <= x[2] and s[2] >= x[0]]
        if below:
            rows.append(min(below))
    rows.sort()
    enc = sorted(x[0] for x in words if x[4] == "913")
    dec = [x for x in words if x[4] in ("lookup", "outer")]
    badges = [x for x in words if x[4].startswith("r=")]
    rot = [x for x in words if x[4] in ("transversal", "logical") and (x[3] - x[1]) > (x[2] - x[0])]
    spans = []
    for x, y0, y1, w in segments(page, horizontal=False):
        if same(w, 2.49, 0.05) and y1 - y0 > 10:
            spans.append(sum(1 for r in rows if y0 + 1 < r < y1 - 1) + 1)
    return rows, enc, dec, badges, rot, sorted(spans), words, legend, y_leg


def check_protocol(name, doc, kind, ft):
    rows, enc, dec, badges, rot, spans, words, legend, y_leg = protocol_structure(doc[0])
    if len(rows) != 8:
        return fail(f"{name}: expected 8 register rows, found {len(rows)}")
    n = 7 if kind == "ccc" else 12
    (ok if len(enc) == n and len(dec) == n else fail)(f"{name}: {n} encoders and {n} decoders ({len(enc)}, {len(dec)})")
    want = [1, 1, 1, 1, 3, 3, 7] if kind == "ccc" else [1] * 12
    (ok if spans == want else fail)(f"{name}: each round's syndromes routed to its receiver, rows spanned {spans}")
    swname = "transversal" if ft else "logical"
    sw = sorted((x for x in rot if x[4] == swname), key=lambda x: x[0])
    (ok if len(sw) == 3 else fail)(f"{name}: three {swname} swaps ({len(sw)})")
    if len(sw) == 3:
        yc = lambda x: (x[1] + x[3]) / 2
        at = lambda x: min(range(1, 7, 2), key=lambda i: abs(yc(x) - (rows[i] + rows[i + 1]) / 2))
        first, last = sw[:2], sw[2]
        good = sorted(at(x) for x in first) == [1, 5] and at(last) == 3 and max(x[0] for x in first) < last[0]
        if kind == "ccc":   # rounds 2 and 3 sit between the swap levels
            good = good and sum(1 for e in enc if first[0][0] < e < last[0]) == 2 and sum(1 for e in enc if e > last[0]) == 1
        else:               # swap after rounds: every encoder before the first swap
            good = good and max(enc) < min(x[0] for x in first)
        (ok if good else fail)(f"{name}: swaps at R1 and R3, then R2, in the protocol's order")
    # "logical" names only the bare swaps (rotated); the outer levels' decoders read "outer"
    flat_logical = sum(1 for x in words if x[4] == "logical" and (x[3] - x[1]) <= (x[2] - x[0]))
    outer = sum(1 for x in words if x[4] == "outer")
    (ok if flat_logical == 0 and outer == (3 if kind == "ccc" else 8) else fail)(
        f"{name}: outer decoders read 'outer', 'logical' only on swaps ({outer} outer, {flat_logical} logical)")
    # rounds: the legend says r once (legend rounds), so no gadget has a badge; FT: a pill on every
    # encoder, decoder and swap
    pills = sum(1 for x in words if x[4] == "FT")
    good = not badges and pills == (2 * n + 3 if ft else 0)
    (ok if good else fail)(f"{name}: {'FT' if ft else 'bare'} version ({len(badges)} badges, {pills} FT pills)")
    # the legend: the zoom level, r once, and (FT) the pill with its implementation
    lt = [x[4] for x in legend]
    r = "3" if ft else "1"
    good = lt[:2] == ["gadget", "view"] and any(t.endswith("=" + r) for t in lt) and "unless" in lt \
        and ((lt.count("FT") == 1 and ":agree" in lt) if ft else "FT" not in lt) \
        and all(t in lt for t in ("corrects", "classical", "channel", "ideal", "fidelity"))
    (ok if good else fail)(f"{name}: a legend under the circuit: gadget view, r={r} unless a badge says otherwise"
                           + (", fault tolerant: ... :agree" if ft else ", no FT entry"))
    # the readout: an ideal teleport decode (hatched decoder) on A's and B's rows, the level
    # stays 3 after it, then \qevaluate's diamonds on rows A and B, right of everything else
    page = doc[0]
    tele = sorted((x for x in words if x[4] == "teleport"), key=lambda x: x[1])
    yc = lambda r: (r.y0 + r.y1) / 2
    bodies = []
    for t in tele:
        import pymupdf
        c = pymupdf.Point((t[0] + t[2]) / 2, (t[1] + t[3]) / 2)
        hit = [d["rect"] for d in gadget_drawings(page) if d["rect"].contains(c) and d["rect"].width < 80]
        if hit:
            bodies.append(min(hit, key=lambda r: r.width * r.height))
    good = len(tele) == 2 and len(bodies) == 2 and all(any(same(yc(r), rows[i], 1.5) for r in bodies) for i in (0, 7)) \
        and all(hatch_pixels(page, r + (3, 3, -3, -3)) > 50 for r in bodies)
    (ok if good else fail)(f"{name}: an ideal (hatched) teleport decode on rows A and B ({len(tele)}, {len(bodies)})")
    if len(bodies) == 2:
        x_end = max(r.x1 for r in bodies)
        after = [x[4] for x in words if x[0] > x_end - 1 and x[4].isdigit()]
        (ok if after == ["3", "3"] else fail)(f"{name}: the end blocks keep level 3 after the decode {after}")
        ds = [d for d in diamonds(page) if d.y1 < y_leg]
        good = len(ds) == 2 and same(yc(ds[0]), rows[0], 1) and same(yc(ds[1]), rows[7], 1) and ds[0].x0 > x_end
        (ok if good else fail)(f"{name}: the readout (\\qevaluate) joins rows A and B after the decode")


def test_v1_look(doc):
    """tests/v1-look.tex: the v1.0 look (see the test's header)."""
    page = doc[0]
    words = page.get_text("words")
    draws = page.get_drawings()
    h = segments(page)

    def word(t):
        return [w for w in words if w[4] == t]

    # 1: level by thickness
    rows, _ = wire_rows(h, 4, ymax=90)
    widths = [max(s[3] for s in on_row(h, y)) for y in rows]
    want = [0.797, 1.594, 2.590, 3.587]
    (ok if len(rows) == 4 and all(same(a, b, 0.02) for a, b in zip(widths, want)) else fail)(
        f"v1-look: levels 0-3 are {[round(w, 2) for w in widths]}bp wide (0.8/1.6/2.6/3.6pt)")
    (ok if not any("R=" in w[4] for w in words) else fail)("v1-look: no level tag reads R=")
    (ok if word("×9") else fail)("v1-look: the level tag carries its count (×9)")

    # 2: the wedge encoder, its FT pill and badge
    enc = [d for d in gadget_drawings(page) if d["rect"].contains(ink_rect(word("913")[0][:4]))
           and d["rect"].y1 < 145]
    good = False
    if enc:
        d = enc[0]
        r, pts = d["rect"], vertices(d)
        left = [p.y for p in pts if same(p.x, r.x0, 0.3)]
        right = [p.y for p in pts if same(p.x, r.x1, 0.3)]
        if left and right:
            hl, hr = max(left) - min(left), max(right) - min(right)
            good = same(hr - hl, 2 * 1.8 * 72 / 25.4, 0.4)
    (ok if good else fail)("v1-look: the encoder is a wedge, its right side 2 x 1.8mm taller than its left")
    pills = [d["rect"] for d in draws if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None
             and any(it[0] == "c" for it in d["items"])]
    good = enc and any(same((p.x0 + p.x1) / 2, enc[0]["rect"].x1, 1) and same((p.y0 + p.y1) / 2, enc[0]["rect"].y0, 1)
                       for p in pills)
    (ok if good else fail)("v1-look: an FT pill sits on the wedge's top right corner")
    ft, r3 = word("FT"), word("r=3")
    good = len(r3) == 2 and any(same(b[1] + b[3], f[1] + f[3], 2.4) and b[2] < f[0] for b in r3 for f in ft)
    (ok if good else fail)("v1-look: the r=3 badges, one left of the encoder's pill")
    (ok if not [w for w in word("syndrome") + word("set") if w[1] < 180] else fail)(
        "v1-look: no syndrome-set stubs (diagram 2)")

    # 2: \qtdecode is the decoder's trapezoid (wide side up), not a hexagon
    tele = [d for d in gadget_drawings(page) if d["rect"].contains(ink_rect(word("teleport")[0][:4]))]
    good = False
    if tele:
        r, pts = tele[0]["rect"], vertices(tele[0])
        top = [p.x for p in pts if same(p.y, r.y0, 0.3)]
        bot = [p.x for p in pts if same(p.y, r.y1, 0.3)]
        good = len(pts) <= 12 and top and bot and (max(top) - min(top)) > (max(bot) - min(bot)) + 5
    (ok if good else fail)("v1-look: \\qtdecode is a trapezoid, wide side up")

    # 2: the routed arrow ends on the decoder's top edge, two columns right of the encoder
    dec = [d["rect"] for d in gadget_drawings(page) if d["rect"].contains(ink_rect(word("lookup")[0][:4]))]
    route = [d["rect"] for d in draws if same(d.get("width") or 0, 2.49, 0.05) and d.get("color") == (0, 0, 0)
             and d["rect"].height > 10 and d["rect"].width > 10]
    heads = [d["rect"] for d in draws if [it[0] for it in d["items"]] == ["c", "c"]]
    good = dec and enc and route and same(route[0].x0, (enc[0]["rect"].x0 + enc[0]["rect"].x1) / 2, 1.5) \
        and dec[0].x0 < route[0].x1 < dec[0].x1 and any(same(hd.y1, dec[0].y0, 1.2) and dec[0].x0 < hd.x0 < dec[0].x1
                                                        for hd in heads)
    (ok if good else fail)("v1-look: qec to={1}{2} runs from the encoder to the decoder's top edge, with a head")

    # 3: flag, outcome tag, source count
    tris = [d["rect"] for d in draws if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None
            and [it[0] for it in d["items"]] == ["l", "l", "l"]]
    ps = [d["rect"] for d in gadget_drawings(page) if 180 < d["rect"].y0 < 220 and d["rect"].width < 50
          and d["rect"].x0 > 60]
    good = ps and any(t.y1 < ps[0].y0 and ps[0].y0 - t.y1 < 10 and ps[0].x0 < t.x0 < ps[0].x1 for t in tris)
    (ok if good else fail)("v1-look: the post-select carries a flag above its top edge")
    (ok if not word("herald") else fail)("v1-look: no herald stub")
    swaps = [d["rect"] for d in gadget_drawings(page) if d["rect"].height > 60 and d["rect"].width < 60]
    fr = word("frame")
    (ok if swaps and fr and fr[0][0] > swaps[0].x1 and swaps[0].y0 < fr[0][1] < swaps[0].y1 else fail)(
        "v1-look: the swap's outcome tag `frame' on its right")
    src = [d["rect"] for d in gadget_drawings(page) if d["rect"].contains(ink_rect(word("Bell")[0][:4]))]
    cnt = word("×729")
    (ok if src and cnt and cnt[0][1] > src[0].y1 - 1 and src[0].x0 < cnt[0][0] < src[0].x1 else fail)(
        "v1-look: the source's count ×729 under it")

    # 4: the header above the first row
    rnd = word("round")
    encs = sorted((d["rect"] for d in gadget_drawings(page) if 280 < d["rect"].y0 < 360), key=lambda r: r.x0)
    (ok if rnd and encs and rnd[0][3] < encs[0].y0 and encs[0].x0 - 5 < rnd[0][0] < encs[-1].x1 else fail)(
        "v1-look: the column header sits above the first row, over its columns")

    # 5: the margin tree on the node bands
    bands = sorted((d["rect"] for d in sites(page)), key=lambda r: r.y0)
    dots = sorted((d["rect"] for d in draws if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None
                   and same(d["rect"].width, 2.99, 0.1) and same(d["rect"].height, 2.99, 0.1)), key=lambda r: r.y0)
    good = len(bands) == 5 and len(dots) == 5 and all(same(d.x0, dots[0].x0, 0.2) for d in dots) \
        and all(same((d.y0 + d.y1) / 2, (b.y0 + b.y1) / 2, 1.0) for d, b in zip(dots, bands)) \
        and dots[0].x1 < bands[0].x0
    (ok if good else fail)(f"v1-look: \\qtree's five dots on one line, on the bands' centres ({len(dots)} dots)")
    # (a crossed disc is a white fill, then its outline and cross as separate strokes)
    discs = sorted((d["rect"] for d in draws if d.get("fill") == (1.0, 1.0, 1.0)
                    and [it[0] for it in d["items"]] == ["c"] * 4
                    and same(d["rect"].width, d["rect"].height, 0.3) and 5 < d["rect"].width < 9
                    and d["rect"].x1 < (dots[0].x0 if dots else 0)), key=lambda r: r.y0)
    good = len(discs) == 3 and len(dots) == 5 and all(same((c.y0 + c.y1) / 2, (d.y0 + d.y1) / 2, 0.8)
                                                      for c, d in zip(discs, dots[1:4]))
    (ok if good else fail)(f"v1-look: three swaps, at R_1, R_2, R_3 ({len(discs)} found)")

    # 6, 7: stubs carry an arrowhead in the v1.0 look only
    labs = sorted((w for w in words if w[4] == "syndrome"), key=lambda w: w[1])
    stubs = sorted((s for s in segments(page, horizontal=False) if same(s[3], 2.49, 0.05) and s[1] > 520),
                   key=lambda s: s[1])
    got = []
    for lab, st in zip(labs, stubs):
        top = st[1]   # the stub runs down from the trapezoid's narrow side to its label
        got.append(any(same(hd.x0 + hd.width / 2, st[0], 0.8) and abs(hd.y1 - st[2]) < 3.5
                       for hd in (d["rect"] for d in draws if [it[0] for it in d["items"]] == ["c", "c"])))
    (ok if len(labs) == 2 and len(stubs) == 2 and got == [True, False] else fail)(
        f"v1-look: the stub has an Implies head in v1.0, none in legacy look ({got})")


def test_legend(doc):
    """tests/legend.tex: \\qlegend and the legend rounds rule (see the test's header)."""
    page = doc[0]
    words = page.get_text("words")
    draws = page.get_drawings()

    def word(t, y0=0, y1=1e9):
        return [w for w in words if w[4] == t and y0 <= w[1] <= y1]

    def word_at(t, yc, tol=2.5):   # by the vertical centre (span heights differ between engines)
        return [w for w in words if w[4] == t and same((w[1] + w[3]) / 2, yc, tol)]

    # diagram 1: badges only where r departs from legend rounds=3 (or set by hand)
    circ = [w for w in words if w[3] < 40]
    badges = sorted(w[4] for w in circ if w[4].startswith("r="))
    pills = [w for w in circ if w[4] == "FT"]
    (ok if badges == ["r=1", "r=3"] and len(pills) == 2 else fail)(
        f"legend: only the r=1 decoder and the hand-set badge show a badge {badges}, FT pills stay ({len(pills)})")
    lk, r1 = word("lookup"), word("r=1")
    (ok if lk and r1 and lk[0][0] < r1[0][0] < lk[0][2] + 12 else fail)("legend: the r=1 badge sits on the lookup decoder")

    # legend 1: the first line (y of the word `level')
    lev = sorted(word("level"), key=lambda w: w[1])
    if len(lev) != 2:
        return fail(f"legend: expected two `level' captions, found {len(lev)}")
    y_a, y_b = (lev[0][1] + lev[0][3]) / 2, (lev[1][1] + lev[1][3]) / 2
    sw = sorted((s for s in segments(page) if same(s[0], y_a, 2) and s[2] - s[1] > 10 and s[3] > 0.5),
                key=lambda s: s[1])
    widths = [s[3] for s in sw]
    nums = [word_at(str(i), y_a) for i in range(4)]
    good = len(sw) == 4 and all(same(a, b, 0.02) for a, b in zip(widths, [0.797, 1.594, 2.590, 3.587])) \
        and all(n and same(n[0][0], s[2], 4) for n, s in zip(nums, sw))
    (ok if good else fail)(f"legend: level samples 0-3 are {[round(w, 2) for w in widths]}bp, each numbered on its right")
    line = " ".join(w[4] for w in sorted((w for w in words if same((w[1] + w[3]) / 2, y_a, 2.5)), key=lambda w: w[0]))
    (ok if "FT fault tolerant: verified cats, r = 3, :agree" in line else fail)(
        "legend: the ft entry states the settings (\\qecset{ft legend})")
    leg1 = " ".join(w[4] for w in sorted((w for w in words if y_a - 4 < w[1] < y_b - 35),
                                         key=lambda w: (round((w[1] + w[3]) / 4), w[0])))
    (ok if "r=3 unless a badge says otherwise" in leg1 else fail)("legend: the badge entry names legend rounds")
    blackd = [d for d in draws if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None]
    black = [d["rect"] for d in blackd if any(it[0] == "c" for it in d["items"])]   # pills
    pill = [r for r in black if same((r.y0 + r.y1) / 2, y_a, 2.5)]
    tri = [d["rect"] for d in blackd if [it[0] for it in d["items"]] == ["l", "l", "l"]
           and y_a + 5 < d["rect"].y0 < y_a + 20]
    (ok if pill and tri else fail)("legend: a black pill by the ft caption, a flag by the herald caption")
    # ragged right in justified text: entries `legend sep' (1.4em = 14pt) apart, not stretched
    three = word_at("3", y_a)
    gap = pill[0].x0 - three[0][2] if pill and three else None
    (ok if gap is not None and same(gap, 14 * 72 / 72.27, 0.6) else fail)(
        f"legend: a paragraph legend is ragged right, entries 14pt apart ({gap and round(gap, 2)}bp)")
    # the remaining items, left to right and line by line in the order given
    order = ["can", "corrects", "ideal", "classical", "frame", "fidelity"]
    found = [word(t, y_a + 5, y_b - 30) for t in order]
    pos = [((f[0][1] + f[0][3]) / 2, f[0][0]) for f in found if f]
    # each entry right of the one before on the same line, or on a later line
    good = len(pos) == len(order) and all((same(b[0], a[0], 2) and b[1] > a[1]) or b[0] > a[0] + 5
                                          for a, b in zip(pos, pos[1:]))
    (ok if good else fail)(f"legend: the entries in item order {[(round(y), round(x)) for y, x in pos]}")
    hatched = [d["rect"] for d in draws if d.get("fill") == (1.0, 1.0, 1.0) and [it[0] for it in d["items"]] == ["re"]
               and d["rect"].y0 < y_b - 30]
    (ok if hatched and hatch_pixels(page, hatched[0] + (1, 1, -1, -1)) > 10 else fail)("legend: the ideal swatch is hatched")
    arrows = [s for s in segments(page) if same(s[3], 2.49, 0.05)]
    (ok if len(arrows) == 3 else fail)(f"legend: three classical arrows (classical, outcome, table) ({len(arrows)})")
    ds = [r for r in diamonds(page)]
    dots = [d for d in draws if d.get("dashes") not in (None, "[] 0") and d["rect"].width > 10]
    good = len(ds) == 2 and same(ds[0].y0, ds[1].y0, 0.3) and dots and ds[0].x1 <= dots[0]["rect"].x0 + 4
    (ok if good else fail)("legend: the readout is two diamonds joined by a dotted line")

    # legend 2: two columns
    ftw = sorted(word("FT", y_a + 30, y_b - 5), key=lambda w: w[1])
    cl = word("classical", y_a + 30, y_b - 5)
    rd = word("readout", y_a + 30, y_b - 5)
    good = ftw and cl and rd and hatched
    if good:
        sq = [h for h in (d["rect"] for d in draws if d.get("fill") == (1.0, 1.0, 1.0)
                          and [it[0] for it in d["items"]] == ["re"]) if h.y0 > ftw[0][3]]
        pl = [r for r in black if same((r.y0 + r.y1) / 2, (ftw[0][1] + ftw[0][3]) / 2, 2)]
        good = sq and pl and same(sq[0].x0, pl[0].x0, 0.6) and cl[0][0] > 60 and same(cl[0][1], ftw[0][1] - 1.7, 2.5) \
            and sq[0].y0 > ftw[0][3]
    (ok if good else fail)("legend: columns=2 puts entries 1 and 3 in one column, 2 beside 1")
    (ok if word("ideal", y_a + 30, y_b - 5) and not word("(noiseless)", y_a + 30, y_b - 5) else fail)(
        "legend: a caption given as the item's value replaces the default")

    # legend 3: legacy look keeps every logical level at the logical width
    sw = sorted((s for s in segments(page) if same(s[0], y_b, 2) and s[2] - s[1] > 10), key=lambda s: s[1])
    widths = [s[3] for s in sw]
    (ok if len(sw) == 4 and all(same(a, b, 0.02) for a, b in zip(widths, [0.797, 1.594, 1.594, 1.594])) else fail)(
        f"legend: legacy look's samples are {[round(w, 2) for w in widths]}bp (level widths off)")


MM = 72 / 25.4   # bp per mm


def zoom_ladder(page, y_min):
    """The legend's zoom item below y_min: for each of its dots, left to right, whether it is filled
    (the figure's rung); and the ladder's right end."""
    dots = sorted((d for d in page.get_drawings() if same(d["rect"].width, 3.2, 0.1)
                   and same(d["rect"].height, 3.2, 0.1) and d["rect"].y0 > y_min), key=lambda d: d["rect"].x0)
    return [d.get("color") is None for d in dots], max((d["rect"].x1 for d in dots), default=0)


def test_timeview(doc):
    """tests/timeview.tex: the time view (see the test's header)."""
    page = doc[0]
    words = page.get_text("words")
    draws = page.get_drawings()
    h = segments(page)
    u = 4 * MM

    def word(t):
        return [w for w in words if w[4] == t]

    # the axis: its long thin line; t = 0 at its left end
    ax = max((s for s in h if same(s[3], 0.4, 0.05)), key=lambda s: s[2] - s[1], default=None)
    if ax is None:
        return fail("timeview: no time axis")
    x0, y_ax = ax[1], ax[0]
    # every lane is at level 1 after t = 7: its long 1.6pt lifeline
    lanes = sorted({round(s[0], 1) for s in h if same(s[3], THICK, 0.02) and s[2] - s[1] > 100})
    if len(lanes) != 4:
        return fail(f"timeview: expected 4 lifelines, found {lanes}")
    yA, yR1a, yR1b, yB = lanes
    a = sorted((s for s in h if same(s[0], yA, 0.2) and s[3] > 0.7), key=lambda s: s[1])
    good = len(a) == 2 and same(a[0][3], THIN, 0.02) and same(a[1][3], THICK, 0.02) \
        and same(a[0][1], x0, 0.3) and same(a[0][2], x0 + 7 * u, 0.3) and same(a[1][1], x0 + 7 * u, 0.3)
    (ok if good else fail)(f"timeview: lane A is 0.8pt to t = 7, then 1.6pt ({[(round(s[1]-x0, 1), round(s[3], 2)) for s in a]})")
    tags = [w for w in words if w[4] in ("0", "1") and w[3] < yA + 1 and w[3] > yA - 12]
    good = sorted(w[4] for w in tags) == ["0", "1"] and \
        any(w[4] == "1" and same(w[0], x0 + 7 * u, 3) for w in tags)
    (ok if good else fail)("timeview: lane A's numbers 0 (at its start) and 1 (at t = 7)")

    # the decoder on lane B: narrow side 6 units, centred on the lifeline
    lk = [w for w in word("lookup") if same((w[1] + w[3]) / 2, yB, 4)]
    dec = [d for d in gadget_drawings(page) if lk and d["rect"].contains(ink_rect(lk[0][:4]))
           and d["rect"].width < 120]
    good = False
    if dec:
        r, pts = dec[0]["rect"], vertices(dec[0])
        bot = [p.x for p in pts if same(p.y, r.y1, 0.3)]
        good = bot and same(max(bot) - min(bot), 6 * u, 0.4) and same(min(bot), x0 + 13 * u, 0.4) \
            and same((r.y0 + r.y1) / 2, yB, 0.6)
    (ok if good else fail)("timeview: the decoder lasts t = 13..19 (narrow side 6 x 4mm), on lane B")

    # the syndrome message: a double line from (7, A) to (13, R1a)
    msg = [d["rect"] for d in draws if same(d.get("width") or 0, 2.49, 0.05) and d.get("color") == (0, 0, 0)]
    good = any(same(r.x0, x0 + 7 * u, 0.4) and same(r.y0, yA, 0.4) and same(r.y1, yR1a, 1.0)
               and 6 * u - 3 < r.width < 6 * u + 0.5 for r in msg)
    (ok if good else fail)("timeview: the syndromes go from A at t = 7 to R1a at t = 13, a sloped double arrow")

    # the waits: grey bands; A's lasts t = 7..27 and is labelled
    grey = [d["rect"] for d in draws if d.get("fill") and d.get("color") is None
            and all(same(c, 0.87, 0.01) for c in d["fill"])]
    good = any(same(r.x0, x0 + 7 * u, 0.4) and same(r.width, 20 * u, 0.4) and same((r.y0 + r.y1) / 2, yA, 0.4)
               for r in grey) and word("20τ")
    (ok if good else fail)(f"timeview: A waits t = 7..27 (a grey band, `waits 20τ'; {len(grey)} bands)")

    # the frames
    split = [d["rect"] for d in draws if d.get("dashes") and "2.98" in str(d.get("dashes"))]
    good = len(word("loop")) == 1 and word("[r=3]") and len(word("alt")) == 1 and word("[reject]") \
        and split and same(split[0].x0, x0 + 17 * u, 0.4)
    (ok if good else fail)("timeview: a loop frame [r=3], an alt frame split at t = 17 with [reject] after it")

    # the legend under the figure: its first line holds `round view'
    view = [w for w in words if w[4] == "view"]
    if not view:
        return fail("timeview: no legend (`round view')")
    y_leg = view[0][1] - 4
    filled, x1 = zoom_ladder(page, y_leg)
    good = filled == [False, True, False, False, False] and x1 < view[0][0] \
        and any(w[4] == "round" and w[2] < view[0][0] for w in words)
    (ok if good else fail)(f"timeview: the legend's zoom ladder, the second of five dots filled, `round view' ({filled})")

    # the readout and the axis
    ds = [r for r in diamonds(page) if r.y1 < y_leg]
    good = len(ds) == 2 and all(same((r.x0 + r.x1) / 2, x0 + 34 * u, 0.4) for r in ds) \
        and same((ds[0].y0 + ds[0].y1) / 2, yA, 0.4) and same((ds[1].y0 + ds[1].y1) / 2, yB, 0.4)
    (ok if good else fail)("timeview: the readout's diamonds at t = 34 on lanes A and B")
    nums = sorted(int(w[4]) for w in words if w[4].isdigit() and w[1] > y_ax and w[3] < y_leg)
    (ok if nums == list(range(0, 36, 5)) else fail)(f"timeview: the axis reads {nums}")
    bands = sorted((d["rect"] for d in sites(page)), key=lambda r: r.y0)
    names = [w for w in words if w[4] in ("A", "R1", "B")]
    good = len(bands) == 3 and len(names) == 3 and all(n[2] < bands[0].x0 for n in names)
    (ok if good else fail)(f"timeview: three node bands, named on their left ({len(bands)}, {len(names)})")


def test_encap(doc):
    """tests/encap.tex: the encapsulation view (see the test's header)."""
    page = doc[0]
    draws = page.get_drawings()
    words = page.get_text("words")
    blocks = [d["rect"] for d in draws if d.get("fill") == (1.0, 1.0, 1.0) and d.get("color") is not None]
    dots = [d["rect"] for d in draws if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None
            and 2 < d["rect"].width < 5]
    outer = [r for r in blocks if same(next(d.get("width") for d in draws if d["rect"] == r), 2.59, 0.05)]
    if len(outer) != 1:
        return fail(f"encap: expected one level-2 block (2.6pt), found {len(outer)}")
    o = outer[0]
    inner = [r for r in blocks if r != o and o.contains(r)]
    widths = {round(d.get("width"), 2) for d in draws if d["rect"] in inner}
    good = len(inner) == 3 and widths == {1.59}
    (ok if good else fail)(f"encap: the 913 block (2.6pt) holds three 513 blocks (1.6pt) ({len(inner)}, {widths})")
    per = [sum(r.contains(q) for q in dots) for r in inner]
    (ok if per == [3, 3, 3] else fail)(f"encap: each 513 block shows three of its five qubits ({per})")
    gap = [w for w in words if w[4] == "·" and o.contains(ink_rect(w[:4]))
           and not any(r.contains(ink_rect(w[:4])) for r in inner)]
    (ok if gap else fail)("encap: a dots sign stands for the hidden 513 blocks")
    t = [w[4] for w in words]
    good = t.count("913") == 1 and t.count("n=9") == 1 and t.count("513") == 4 and t.count("n=5") == 4
    (ok if good else fail)("encap: headers 913 / n=9 and 513 / n=5")
    tags = [w for w in words if w[4] in ("1", "2")]
    good = [w[4] for w in tags if w[3] < o.y1 + 5] == ["2"] and same(next(w for w in tags if w[4] == "2")[0], o.x0, 9)
    (ok if good else fail)("encap: only the outer block carries its level, 2, at its top left")
    single = [r for r in blocks if r.y0 > o.y1]
    good = len(single) == 1 and sum(single[0].contains(q) for q in dots) == 5 and \
        not [w for w in words if w[4] == "·" and w[1] > o.y1]
    (ok if good else fail)("encap: show=5 draws all five qubits of a 513 block, no dots sign")


def test_topology(doc):
    """tests/topology.tex: the topology view (see the test's header)."""
    page = doc[0]
    draws = page.get_drawings()
    nodes = [d["rect"] for d in draws if d.get("fill") == (1.0, 1.0, 1.0) and d["items"][0][0] == "re"
             and d.get("color") is not None]
    if len(nodes) != 6:
        return fail(f"topology: expected 6 node boxes, found {len(nodes)}")
    y = min(r.y0 for r in nodes)
    chain = sorted((r for r in nodes if same(r.y0, y, 0.5)), key=lambda r: r.x0)
    links = [d for d in draws if d["items"][0][0] == "l" and len(d["items"]) == 1 and d.get("fill") is None
             and same(d.get("width") or 0, THIN, 0.02)]
    def touches(r, q):
        return r.x0 - 1 < q.x < r.x1 + 1 and r.y0 - 1 < q.y < r.y1 + 1
    good = len(links) == 5 and all(sum(touches(r, q) for r in nodes for q in (d["items"][0][1], d["items"][0][2])) == 2
                                   for d in links)
    (ok if good else fail)(f"topology: five 0.8pt links, each from node box to node box ({len(links)})")
    arcs = [d for d in draws if d["items"][0][0] == "c" and len(d["items"]) == 1 and (d.get("dashes") or "[] 0").startswith("[]")]
    above = sorted(round(d["width"], 2) for d in arcs if d["rect"].y1 < chain[0].y0 + 6)
    below = [round(d["width"], 2) for d in arcs if d["rect"].y0 > chain[0].y1 - 6]
    good = above == [2.59, 2.59, 3.59] and below == [1.59]
    (ok if good else fail)(f"topology: spans above the chain 2.6/2.6/3.6pt, [qec below] under it 1.6pt ({above}, {below})")
    labels = [d["rect"] for d in draws if same(d.get("width") or 0, 1.49, 0.05) and d.get("fill") == (1.0, 1.0, 1.0)]
    words = page.get_text("words")
    good = len(labels) == 3 and sorted(w[4] for w in words if any(r.contains(ink_rect(w[:4])) for r in labels)) \
        == ["C2", "C2", "C3"]
    (ok if good else fail)(f"topology: the spans' labels C_2, C_2, C_3 in doubled boxes ({len(labels)})")
    dm = diamonds(page)
    probe = [d for d in draws if d["items"][0][0] == "c" and not (d.get("dashes") or "[] 0").startswith("[]")]
    good = len(dm) == 2 and len(probe) == 1 and any(w[4] == "F" for w in words) and \
        all(any(same(p.x, (r.x0 + r.x1) / 2, 0.6) and same(p.y, (r.y0 + r.y1) / 2, 0.6)
                for p in (probe[0]["items"][0][1], probe[0]["items"][0][-1])) for r in dm)
    (ok if good else fail)("topology: the probe A-C is dotted, a diamond at each end, labelled F")


def test_free_gadgets(doc):
    """tests/free-gadgets.tex: \\qgadget outside quantikz (see the test's header)."""
    page = doc[0]
    gd = gadget_drawings(page)
    words = page.get_text("words")
    look = sorted((w for w in words if w[4] == "lookup"), key=lambda w: w[1])
    decs = [next(d for d in gd if d["rect"].contains(ink_rect(w[:4]))) for w in look]
    pills = [d["rect"] for d in page.get_drawings() if d.get("fill") == (0.0, 0.0, 0.0) and d.get("color") is None
             and 8 < d["rect"].width < 11]
    def shape(d):
        r, pts = d["rect"], vertices(d)
        top = [p.x for p in pts if same(p.y, r.y0, 0.3)]
        bot = [p.x for p in pts if same(p.y, r.y1, 0.3)]
        return r.width, max(top) - min(top), max(bot) - min(bot)
    if len(decs) != 2 or len(pills) != 2:
        return fail(f"free-gadgets: expected two decoders with pills ({len(decs)}, {len(pills)})")
    a, b = shape(decs[0]), shape(decs[1])
    good = all(same(x, y, 0.3) for x, y in zip(a, b)) and same(a[1] - a[2], 6 * MM, 0.4)
    (ok if good else fail)(f"free-gadgets: the free decoder has the circuit decoder's outline ({a} vs {b})")
    off = [(p.x1 - d["rect"].x1, p.y0 - d["rect"].y0) for d, p in zip(decs, sorted(pills, key=lambda r: r.y0))]
    good = all(same(x, y, 0.6) for x, y in zip(off[0], off[1]))
    (ok if good else fail)(f"free-gadgets: both carry the FT pill on the same corner ({off})")
    enc = next((d for d in gd if any(w[4] == "913" and d["rect"].contains(ink_rect(w[:4])) for w in words)), None)
    good = False
    if enc:
        r, pts = enc["rect"], vertices(enc)
        left = [p.y for p in pts if same(p.x, r.x0, 0.3)]
        good = same(r.height - (max(left) - min(left)), 2 * 1.8 * MM, 0.4)
    (ok if good else fail)("free-gadgets: the free encoder widens to the right (2 x 1.8mm)")
    tv = [w for w in words if w[4] == "transversal"]
    good = tv and (tv[0][3] - tv[0][1]) > 2 * (tv[0][2] - tv[0][0])
    (ok if good else fail)("free-gadgets: the swap's text is turned up")


GEOMETRY_TESTS = {"timeview": test_timeview, "encap": test_encap, "topology": test_topology, "free-gadgets": test_free_gadgets, "legend": test_legend, "v1-look": test_v1_look, "tdecode": test_tdecode, "postselect": test_postselect, "ideal": test_ideal, "evaluate": test_evaluate, "compact": test_compact, "background": test_background, "cfg": test_cfg, "chain": lambda d: (test_chain(d), test_chain_more(d)), "composite": test_composite, "repeater": test_repeater, "measure": test_measure, "distill": test_distill, "convert": test_convert,
                  "teleport": test_teleport, "network": test_network, "level-colors": test_level_colors, "expand": test_expand, "swap-ports": test_swap_ports, "gadgets": test_gadgets, "stubs": test_stubs, "level-out": test_level_out,"swap": test_swap, "swap-restart": test_swap_restart, "wires": test_wires,
                  "legacy-name": test_legacy_name, "version-guard": test_version_guard}


def check_geometry():
    try:
        import pymupdf
    except ImportError:
        try:
            import fitz as pymupdf  # older PyMuPDF
        except ImportError:
            warn("PyMuPDF not installed (pip install pymupdf): geometry checks skipped")
            return
    for name, fn in GEOMETRY_TESTS.items():
        pdf = BUILD / "tests" / f"{name}.pdf"
        if not pdf.exists():
            fail(f"{pdf} missing (is tests/{name}.tex still there?)")
            continue
        fn(pymupdf.open(pdf))
    check_stub_labels("qultikz-demo", pymupdf.open(BUILD / "qultikz-demo.pdf"))
    for kind in ("ccc", "3xx"):
        for ft in (False, True):
            name = f"{kind}_3r_913_{'ft' if ft else 'bare'}"
            pdf = BUILD / "examples" / f"{name}.pdf"
            if not pdf.exists():
                fail(f"{pdf} missing (is examples/{name}.tex still there?)")
                continue
            check_protocol(name, pymupdf.open(pdf), kind, ft)
    pdf = BUILD / "examples" / "composition_3r.pdf"
    if not pdf.exists():
        fail(f"{pdf} missing (is examples/composition_3r.tex still there?)")
    else:
        page = pymupdf.open(pdf)[0]
        view = [w for w in page.get_text("words") if w[4] == "view"]
        filled, _ = zoom_ladder(page, view[0][1] - 4) if view else ([], 0)
        good = filled == [True, False, False, False, False] and \
            [w[4] for w in page.get_text("words") if w[1] > view[0][1] - 4] == ["network", "view"]
        (ok if good else fail)(f"composition_3r: the legend names its zoom level, network ({filled})")


if __name__ == "__main__":
    print("== logs")
    check_logs()
    print("== geometry")
    check_geometry()
    print(f"== {len(failures)} failure(s), {len(warnings)} warning(s)")
    sys.exit(1 if failures else 0)
