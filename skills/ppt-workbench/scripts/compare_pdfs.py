"""Compare slide pages in two PDFs exported with the same renderer."""

import argparse
import json
import math
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    pymupdf = None


def difference(before, after, dpi, channel_tolerance):
    if any(abs(a - b) > 0.1 for a, b in zip(before.rect, after.rect)):
        return {"reason": "page geometry", "identical": False}
    a = before.get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB, alpha=False)
    b = after.get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB, alpha=False)
    if (a.width, a.height) != (b.width, b.height):
        return {"reason": "raster dimensions", "identical": False}
    old, new = a.samples, b.samples
    if old == new:
        return {"different_ratio": 0.0, "identical": True}
    changed = sum(
        abs(r1 - r2) > channel_tolerance or abs(g1 - g2) > channel_tolerance
        or abs(b1 - b2) > channel_tolerance
        for r1, g1, b1, r2, g2, b2 in zip(
            old[::3], old[1::3], old[2::3], new[::3], new[1::3], new[2::3])
    )
    return {"different_ratio": changed / (a.width * a.height), "identical": False}


def compare(before, after, skipped, dpi, channel_tolerance, max_ratio):
    report = {"errors": [], "pages": []}
    with pymupdf.open(before) as first, pymupdf.open(after) as second:
        if not first.is_pdf or not second.is_pdf:
            raise ValueError("Both inputs must be PDFs")
        if len(first) != len(second):
            report["errors"].append(f"Page count changed: {len(first)} → {len(second)}")
            return report
        if not skipped <= set(range(1, len(first) + 1)):
            raise ValueError("Ignored page is outside the PDF page range")
        if len(skipped) == len(first):
            raise ValueError("No pages left to compare")
        for index, page in enumerate(first):
            number = index + 1
            if number in skipped:
                report["pages"].append({"page": number, "ignored": True})
                continue
            change = difference(page, second[index], dpi, channel_tolerance)
            report["pages"].append({"page": number, **change})
            if "reason" in change or change["different_ratio"] > max_ratio:
                detail = change.get("reason")
                if detail is None:
                    detail = f"{change['different_ratio']:.3%} of pixels changed"
                report["errors"].append(f"Page {number}: {detail}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--ignore-page", action="append", type=int, default=[], metavar="N",
                        help="skip a known changed page by 1-based page number; repeat as needed")
    parser.add_argument("--dpi", type=int, default=96)
    parser.add_argument("--channel-tolerance", type=int, default=0,
                        help="ignore pixel-channel differences of at most this many RGB levels")
    parser.add_argument("--max-ratio", type=float, default=0.0,
                        help="allow this fraction of changed pixels on each compared page")
    args = parser.parse_args()
    if args.dpi <= 0 or not 0 <= args.channel_tolerance <= 255:
        parser.error("DPI must be positive and channel tolerance must be in [0, 255]")
    if not math.isfinite(args.max_ratio) or not 0 <= args.max_ratio <= 1:
        parser.error("Max ratio must be in [0, 1]")
    if pymupdf is None:
        parser.error("Install PyMuPDF in the Python environment used for this command")
    try:
        report = compare(args.before, args.after, set(args.ignore_page), args.dpi,
                         args.channel_tolerance, args.max_ratio)
    except (OSError, RuntimeError, ValueError) as exc:
        report = {"errors": [str(exc)], "pages": []}
    print(json.dumps(report, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
