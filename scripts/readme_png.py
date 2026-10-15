#!/usr/bin/env python3
"""Render pages of a PDF to PNG, cropped to their content (for README images).

Usage:  python3 scripts/readme_png.py <pdf> <page>:<out.png> [<page>:<out.png> ...]
Pages are 1-based. Needs PyMuPDF (pip install pymupdf).
"""
import sys

import pymupdf

DPI, MARGIN = 110, 12   # margin in PDF points around the content


def content_box(page):
    box = pymupdf.Rect()
    for b in page.get_text("blocks"):
        box |= pymupdf.Rect(b[:4])
    for d in page.get_drawings():
        box |= d["rect"]
    return (box + (-MARGIN, -MARGIN, MARGIN, MARGIN)) & page.rect


def main():
    doc = pymupdf.open(sys.argv[1])
    for spec in sys.argv[2:]:
        num, out = spec.split(":", 1)
        page = doc[int(num) - 1]
        page.get_pixmap(dpi=DPI, clip=content_box(page)).save(out)
        print(f"{out}  (page {num})")


if __name__ == "__main__":
    main()
