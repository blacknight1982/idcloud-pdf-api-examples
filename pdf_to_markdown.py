"""Preserve the source and page for retrieval and citations."""
import json
import re
from client import fetch, save

data, _ = fetch("markdown", "quote.pdf", "quote.md")
md = data.decode("utf-8")
print(md)
parts = re.split(r"(?m)^## Page (\d+)\s*$", md)
pages = [{"source": "quote.pdf", "page": int(number), "text": body.strip()}
         for number, body in zip(parts[1::2], parts[2::2])]
if not pages or "| Oak trim | 3 | 8.00 | 24.00 |" not in pages[0]["text"]:
    raise SystemExit("Check the first page and table formatting.")
save("quote.md", data)
save("pages.jsonl", "".join(json.dumps(p) + "\n" for p in pages).encode())
