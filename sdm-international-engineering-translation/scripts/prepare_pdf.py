#!/usr/bin/env python3
"""Local, page-indexed PDF extraction. Requires PyMuPDF; no network or OCR."""
import argparse
import json
from pathlib import Path

def selection(spec, total):
    if not spec:
        return list(range(1, total + 1))
    chosen = set()
    for term in spec.split(","):
        parts = term.strip().split("-")
        if len(parts) not in (1, 2):
            raise ValueError(f"Invalid page range: {term}")
        start, end = int(parts[0]), int(parts[-1])
        if not 1 <= start <= end <= total:
            raise ValueError(f"Page range out of bounds: {term}")
        chosen.update(range(start, end + 1))
    return sorted(chosen)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--pages", help="1-based page ranges, e.g. 1-3,9")
    ap.add_argument("--tables", action="store_true", help="Try native table detection; verify against source")
    ap.add_argument("--dpi", type=int, default=220, help="Raster page resolution (default 220)")
    args = ap.parse_args()
    if not 72 <= args.dpi <= 600:
        ap.error("--dpi must be 72–600")
    try:
        import fitz
    except ImportError:
        ap.error("PyMuPDF is not installed; use an available PDF extractor instead.")
    args.out.mkdir(parents=True, exist_ok=True)
    with fitz.open(args.source) as pdf:
        try:
            pages = selection(args.pages, len(pdf))
        except ValueError as exc:
            ap.error(str(exc))
        index = {"source": str(args.source.resolve()), "total_pages": len(pdf), "processed_pages": pages}
        for number in pages:
            p = pdf[number - 1]
            stem = f"page-{number:04}"
            blocks = [
                {"id": f"p{number}-b{i}", "bbox": list(b[:4]), "text": b[4].strip()}
                for i, b in enumerate(p.get_text("blocks", sort=True), 1)
                if b[6] == 0 and b[4].strip()
            ]
            txt = "\n".join(b["text"] for b in blocks)
            images = [{"bbox": list(i["bbox"]), "width": i.get("width"), "height": i.get("height")}
                      for i in p.get_image_info()]
            area = max(p.rect.get_area(), 1)
            image_coverage = max((max(0, (fitz.Rect(i["bbox"]) & p.rect).get_area()) / area
                                  for i in images), default=0)
            useful = sum(c.isalpha() or c.isdigit() for c in txt)
            suspect = "\ufffd" in txt or "(cid:" in txt
            needs_review = useful < 35 or suspect or image_coverage >= 0.35
            data = {"source_page": number, "rect": list(p.rect), "blocks": blocks,
                    "image_regions": images, "has_vector_drawings": bool(p.get_drawings()),
                    "needs_visual_or_ocr_review": needs_review,
                    "review_reason": "Sparse or suspect text / substantial image; inspect page before OCR" if needs_review else
                                     "Native text present; still inspect any image and vector labels"}
            if args.tables:
                try:
                    data["tables"] = [{"bbox": list(t.bbox), "rows": t.extract()}
                                      for t in p.find_tables().tables]
                except (AttributeError, RuntimeError, ValueError) as e:
                    data["table_detection_error"] = str(e)
            if needs_review:
                raster = args.out / f"{stem}.png"
                p.get_pixmap(dpi=args.dpi, alpha=False).save(raster)
                data["review_raster"] = raster.name
            (args.out / f"{stem}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            (args.out / f"{stem}.txt").write_text(txt, encoding="utf-8")
        (args.out / "run-manifest.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Processed {len(pages)} of {index['total_pages']} source pages. Review flags are heuristic, not proof of completeness.")

if __name__ == "__main__":
    main()
