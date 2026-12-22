# PDF to CSV, invoice OCR and Markdown in Python

Try [IDCloud PDF to Structured Data on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data) with two synthetic PDFs. Run the examples offline first, then compare the same files with live results. Python 3.10+ is all you need.

**[Start free on BASIC](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing)** · **[Open the Playground](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/playground)** · **[Read the tutorials](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/tutorials)**

> **Privacy** — Use only synthetic, public or fully redacted PDFs you have permission to share. RapidAPI logs may include filenames, PDF content and extracted results. API providers can view those logs. Keep your key, uploads and live responses out of Git.

**[Python tutorial — Extract PDF tables to CSV and catch errors that still add up to $94](pdf-table-extraction-python.md)** · Run a local extraction with pdfplumber, check the line items and compare the result with the API.

**[Python tutorial — How invoice OCR turned a $147.50 total into a phantom subtotal](invoice-ocr-python.md)** · [Run the offline check](check_invoice.py) to catch misclassified amounts and distinguish missing tax from zero before importing into an ERP.

**[Python tutorial — PDF to Markdown for RAG — Does oak trim cost $8 or $24?](pdf-to-markdown-rag-python.md)** · [Retrieve a table row](retrieve_quote.py) with column labels, currency and a page citation using only Python.

## Pick a sample

| Goal | Input PDF | Recorded output | Python |
| --- | --- | --- | --- |
| Import a table into a spreadsheet | [Workshop quote](quote.pdf) | [CSV](quote.csv) | [Table extraction](pdf_to_csv.py) |
| Read a scanned invoice | [Orchard Supply scan](invoice-scan.pdf) | [JSON fields](invoice-fields.json) | [Invoice OCR](invoice_ocr.py) |
| Prepare text and tables for retrieval | [Workshop quote](quote.pdf) | [Markdown](quote.md) | [Markdown and JSONL](pdf_to_markdown.py) |

## Replay in under a minute

Use **Code → Download ZIP**, unzip it, then open a terminal in the folder containing this README. These commands read saved responses and write to `output/`. They make no network requests.

```bash
python3 pdf_to_csv.py
python3 invoice_ocr.py
python3 pdf_to_markdown.py
```

## Try one live request

Choose [BASIC](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing) for 30 requests per month. Review current quotas and bandwidth charges before subscribing. Find your app's X-RapidAPI-Key in the Playground. Run one command and paste the key at the hidden prompt. Each command uploads the corresponding sample once.

```bash
python3 pdf_to_csv.py --live
python3 invoice_ocr.py --live
python3 pdf_to_markdown.py --live
```

The [shared client](client.py) also accepts RAPIDAPI_KEY from the environment. It sends a multipart file over HTTPS to the RapidAPI host. Each PDF must be at most 5 MiB and 10 pages.

## What to check

### [PDF table extraction to CSV](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/tutorials/how-to-extract-tables-from-pdf-to-csv-using-python)

`POST /v1/tables.csv?table=1` selects the first ruled table. The two rows total USD 94.00. The printed total outside the grid should never become a third item.

```csv
item,qty,unit_price,amount
Birch panel,2,35.00,70.00
Oak trim,3,8.00,24.00
```

### [Scanned invoice to structured JSON](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/tutorials/how-to-convert-scanned-pdf-invoices-to-structured-json)

`POST /v1/invoice?lang=en` reads invoice 4827. The document lists USD 147.50 as the total. Neither subtotal nor tax is printed, so both fields should stay null. Inspect the evidence and the scan before using the amounts. Send one short invoice with up to 6,000 UTF-8 bytes of normalized text.

### [PDF to Markdown for AI and RAG](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/tutorials/how-to-convert-pdf-to-markdown-for-ai-and-rag-applications)

`POST /v1/markdown` keeps the table and surrounding digital text together. Look up **Oak trim** in `output/pages.jsonl`. The answer should cite quote.pdf, page 1, and distinguish the unit price of USD 8.00 from the line amount of USD 24.00. The JSONL file is generated locally.

## Response provenance and troubleshooting

CSV and Markdown are local API response bodies checked byte for byte against the sample quote. The invoice fixture contains only the fields recorded in a local OCR and model run. The live invoice example saves the complete response as `output/invoice.json`. OCR and model output can vary.

- **401 or 403** — Check the active plan, app key and host in the Playground.
- **413** — Check file size, page count and invoice text length.
- **422** — Check the file and whether its layout fits the endpoint.
- **429 or 503** — Review usage and any Retry-After header before trying again. These scripts never retry automatically.
