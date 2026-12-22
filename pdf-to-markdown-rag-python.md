# PDF to Markdown for RAG — Does oak trim cost $8 or $24?

Ask a purchasing assistant “How much is one piece of oak trim on quote Q-1042?” Suppose its retriever finds this exact line.

```text
| Oak trim | 3 | 8.00 | 24.00 |
```

The right number made it into the search result. So did a second, equally real number. Which one belongs in the unit price field?

Open [the one-page quote](quote.pdf) and look one row up. The column headings settle it. **One piece costs USD 8.00. Three pieces cost USD 24.00.** The whole quote comes to USD 94.00.

I run IDCloud PDF to Structured Data. This walkthrough uses a synthetic quote and a recorded Markdown response to test the retrieval step of retrieval-augmented generation (RAG). You can inspect exactly what an AI assistant would receive before spending anything on embeddings or generation.

[Get the Python examples on GitHub](https://github.com/blacknight1982/idcloud-pdf-api-examples) · [Try the free BASIC plan on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing)

## 1. Inspect the Markdown before cutting it into chunks

[Download the repository ZIP](https://github.com/blacknight1982/idcloud-pdf-api-examples/archive/refs/heads/main.zip), unzip it and open a terminal in the folder containing `quote.pdf`. You only need Python 3.10 or later.

```bash
python3 pdf_to_markdown.py
```

This replays [quote.md](quote.md) offline. Here is the complete recorded Markdown.

```markdown
## Page 1

Birch Workshop
Quote Q-1042 / Sample data / USD

| Item | Qty | Unit price | Amount |
| --- | --- | --- | --- |
| Birch panel | 2 | 35.00 | 70.00 |
| Oak trim | 3 | 8.00 | 24.00 |

Total: $94.00
```

The [conversion client](pdf_to_markdown.py) uses the page heading to create one JSON record per page in `output/pages.jsonl`. It adds the filename locally. For a short document like this, sending the entire page to a model is a reasonable choice.

Now imagine the same table has 500 rows. A fixed-size cut just before “Oak trim” would leave the heading in the previous chunk. Even a perfect search for the item name would return a row without its labels. The currency sits farther away, above the table.

## 2. Give each row enough context to stand alone

Run the included [retrieval script](retrieve_quote.py) from the same folder.

```bash
python3 retrieve_quote.py "Oak trim"
```

Here is the offline output.

```text
quote.pdf, page 1
Birch Workshop / Quote Q-1042 / Sample data / USD
Item = Oak trim | Qty = 3 | Unit price = 8.00 | Amount = 24.00
```

The script pairs each cell with the header in the same position. In Python, the key operation is `dict(zip(header, values))`. It checks the column count first because `zip` silently stops when the shorter list ends.

The retriever matches an item name exactly, ignoring case. It carries the quote ID and currency alongside the row and keeps the filename and page for a citation. An assistant can now answer “USD 8.00 per piece (quote Q-1042, page 1)” and a reviewer can open the PDF to verify it.

## 3. Test what happens when the answer is ambiguous

A second copy of the same quote could enter your index through an email attachment. Would your application quietly select the first match? Run the included [test_quote.py](test_quote.py) with `python3 test_quote.py`.

```python
import json
from pathlib import Path
from retrieve_quote import retrieve

pages = [json.loads(line) for line in
         Path("output/pages.jsonl").read_text(encoding="utf-8").splitlines()]
hit = retrieve(pages, "oak trim")
assert (hit["source"], hit["page"]) == ("quote.pdf", 1)
assert "Q-1042" in hit["context"] and "USD" in hit["context"]
assert hit["fields"]["Unit price"] == "8.00"
assert hit["fields"]["Amount"] == "24.00"

for data, item, count in [(pages, "Pine", 0), (pages + pages, "Oak trim", 2)]:
    try:
        retrieve(data, item)
    except ValueError as error:
        assert str(error).startswith(f"{count} matches")
    else:
        raise AssertionError("Expected a review instead of a single answer")
print("PASS — prices, citation, missing item and duplicate match")
```

The duplicate test repeats the page in memory. Both copies contain the correct prices. The test checks whether the retriever admits it found two matches. In a real purchasing system, narrow the search by supplier, quote ID and revision before choosing a row.

## 4. Compare a fresh API response

**Use the synthetic quote for this walkthrough.** RapidAPI logs may include filenames, uploaded PDFs and extracted results. API providers may be able to view those logs. Keep confidential purchasing documents out of this test.

Choose [BASIC on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing), review the current free quota and bandwidth charges, and find your app key in the [Playground](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/playground). Enter it at the hidden prompt or set `RAPIDAPI_KEY` locally.

```bash
python3 pdf_to_markdown.py --live && python3 retrieve_quote.py "Oak trim" && python3 test_quote.py
```

Only the first command makes a network request. It uploads `quote.pdf` as the multipart field `file` to `POST /v1/markdown` and refreshes the local output files. The remaining commands inspect the new result. Compare `output/quote.md` with the original `quote.md` if the checks fail.

## Where this approach stops working

This example assumes a simple pipe table with a header on the same page. Escaped pipes, merged cells and tables that continue onto a new page need additional parsing. The script performs a keyword lookup and never calls a language model.

For a larger index, try storing the labeled row as searchable text with its source, page and document revision as metadata. Keep a link to the parent page. A question about one item needs its row. A question about why the full quote totals $94 needs **both** rows. Test those two questions separately.

*Written with AI assistance using a synthetic PDF and recorded API output.*
