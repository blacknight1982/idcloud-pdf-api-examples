"""Retrieve a self-contained row from the bundled workshop quote."""
import json
import re
import sys
from pathlib import Path


def cells(line):
    return [cell.strip() for cell in line.strip("|").split("|")]


def rows(page):
    context, header = [], None
    for line in map(str.strip, page["text"].splitlines()):
        if not (line.startswith("|") and line.endswith("|")):
            header = None
            if line:
                context.append(line)
            continue
        if header is None:
            header = cells(line)
            if len(set(header)) != len(header) or "Item" not in header:
                raise ValueError("Check the quote table header")
            continue
        values = cells(line)
        if len(values) != len(header):
            raise ValueError("Check the number of columns")
        if all(re.fullmatch(r":?-{3,}:?", v) for v in values):
            continue
        yield {"source": page["source"], "page": page["page"],
               "context": " / ".join(context), "fields": dict(zip(header, values))}


def retrieve(pages, item):
    hits = [r for page in pages for r in rows(page)
            if r["fields"]["Item"].casefold() == item.strip().casefold()]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} matches for {item!r}. Check the item and quote ID.")
    return hits[0]


if __name__ == "__main__":
    path = Path(__file__).resolve().parent / "output" / "pages.jsonl"
    if not path.exists():
        raise SystemExit("Run python3 pdf_to_markdown.py first.")
    pages = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    try:
        hit = retrieve(pages, " ".join(sys.argv[1:]) or "Oak trim")
    except ValueError as exc:
        raise SystemExit(str(exc))
    print(f"{hit['source']}, page {hit['page']}")
    print(hit["context"])
    print(" | ".join(f"{k} = {v}" for k, v in hit["fields"].items()))
