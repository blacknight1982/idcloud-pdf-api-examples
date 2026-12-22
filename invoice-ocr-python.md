# Invoice OCR in Python — How a $147.50 total became a phantom subtotal

The invoice said **Total USD 147.50**. Our API returned HTTP 200, read every digit correctly, and put `"147.50"` in **two** fields.

One was the total. The other was a subtotal the supplier never printed.

I run IDCloud PDF to Structured Data. We caught this on a synthetic invoice while testing the API through RapidAPI. After the fix, we kept the scan and corrected output so anyone can repeat the test. If you’re building an accounts payable integration, try breaking the result yourself before you connect it to your ERP.

[Get the Python examples on GitHub](https://github.com/blacknight1982/idcloud-pdf-api-examples) · [Try the free BASIC plan on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing)

## Read the invoice before you read the JSON

Open [invoice-scan.pdf](https://github.com/blacknight1982/idcloud-pdf-api-examples/blob/main/invoice-scan.pdf). Find the three maple wood panels, then look at the amount underneath. Which line tells you how much tax was charged?

There isn’t one. The document gives you enough information to record a total. It leaves the tax breakdown unresolved.

Here are the [recorded fields](https://github.com/blacknight1982/idcloud-pdf-api-examples/blob/main/invoice-fields.json) after the fix.

```json
{
  "vendor": "ORCHARD SUPPLY",
  "invoice_number": "4827",
  "invoice_date": "2026-10-15",
  "currency": "USD",
  "subtotal": null,
  "tax": null,
  "total": "147.50"
}
```

A tempting shortcut is to replace missing tax with zero and check whether subtotal plus tax equals total. With the original error, that gives you **147.50 + 0.00 = 147.50**. The check passes because you supplied the one value needed to make it balance.

Keep these three cases separate when mapping the response into your database.

| JSON input | What your importer can conclude |
| --- | --- |
| `"tax": null` | The extractor supplied no tax amount. Leave it unknown. |
| `"tax": "0.00"` | The extractor reported zero. Check the source for an explicit zero. |
| No `tax` key | The expected field is missing. Check the response format. |

## Reproduce the bug offline

Download the [examples ZIP](https://github.com/blacknight1982/idcloud-pdf-api-examples/archive/refs/heads/main.zip), unzip it, and open a terminal in the folder containing `invoice_ocr.py`. Use Python 3.10 or later. The first command replays the saved fields locally, so you can work without an API key.

```bash
python3 invoice_ocr.py
```

The ZIP includes [check_invoice.py](check_invoice.py) beside the sample. Here is the complete script. The expected values come from reading this specific scan. Keeping them independent of the API response lets us catch a regression even when the response looks plausible.

```python
import json
import sys
from pathlib import Path

# Manually checked against invoice-scan.pdf. Only for this sample.
expected = {
    "vendor": "ORCHARD SUPPLY", "invoice_number": "4827",
    "invoice_date": "2026-10-15", "currency": "USD",
    "subtotal": None, "tax": None, "total": "147.50",
}

def compare(fields):
    errors = []
    for key, value in expected.items():
        if key not in fields:
            errors.append(f"{key} missing")
        elif fields[key] != value:
            errors.append(f"{key} expected {value!r}, got {fields[key]!r}")
    return errors

if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    fields = data.get("fields", data) if isinstance(data, dict) else None
    if not isinstance(fields, dict):
        raise SystemExit("Expected an invoice object")
    errors = compare(fields)
    if errors:
        raise SystemExit("REVIEW | " + " | ".join(errors))
    print("MATCH | 4827 | USD 147.50 | human review required")
```

Run the check, then copy the total into the subtotal in memory. The file on disk stays intact.

```bash
python3 check_invoice.py output/invoice-fields.json
python3 - <<'PY'
import json
from pathlib import Path
from check_invoice import compare

fields = json.loads(Path("invoice-fields.json").read_text())
fields["subtotal"] = fields["total"]
print(compare(fields))
PY
```

```text
MATCH | 4827 | USD 147.50 | human review required
["subtotal expected None, got '147.50'"]
```

Try deleting the tax key with `del fields["tax"]` before the comparison. You’ll see why the code checks membership first. Python’s `fields.get("tax")` would return `None` for both a missing key and an explicit JSON null.

## Run the same scan through OCR

**Use the synthetic PDF for this test.** RapidAPI request and response logs may include filenames, uploaded PDFs and extracted data. API providers may be able to view those logs. Keep customer invoices out of this walkthrough.

Choose [BASIC on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing), check the current free quota and bandwidth charges, then find your app key in the [Playground](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/playground). Paste it at the hidden prompt if you haven’t set `RAPIDAPI_KEY`.

```bash
python3 invoice_ocr.py --live && python3 check_invoice.py output/invoice.json
```

The first command sends one multipart request to `POST /v1/invoice?lang=en` with the PDF in the `file` field. It prints the evidence for the total and saves the full response. The second command reads that response locally. If the first command fails, the shell stops before it can check a stale file.

Look at `evidence.total.page` and `evidence.total.excerpt` alongside the scan. Can you see the label that connects the amount to the total? Check `warnings` and `review_required` before moving on. A match here only confirms that the seven sample fields agree with our transcription.

## Before you import a second copy

Imagine the supplier emails the same invoice again with a new filename. OCR can return the right answer twice. Your accounting system still needs to catch the duplicate.

For a single company, suppose a reviewer has matched Orchard Supply to supplier record `SUP-17`. If that supplier uses unique invoice numbers, you can test the duplicate rule locally.

```python
seen = set()
for filename in ["invoice-scan.pdf", "forwarded-copy.pdf"]:
    key = ("SUP-17", "4827")
    print(filename, "duplicate review" if key in seen else "stage for review")
    seen.add(key)
```

In a shared system, enforce that rule with a database uniqueness constraint scoped to the company, supplier ID and invoice number. Preserve leading zeros. If a supplier reuses numbers, route collisions to a reviewer who can compare dates and documents. Never silently discard a possible correction.

The regression test I’d keep is simple. Pick one invoice where a field is deliberately absent. Write down exactly what should stay empty. Then make sure your importer can leave it that way.

*Written with AI assistance. The example uses a synthetic scan and previously recorded extraction results.*
