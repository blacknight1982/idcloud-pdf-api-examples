# Extract PDF tables to CSV in Python and catch errors that still add up to $94

Two line items add up to \$94.00. The PDF says \$94.00. The CSV has the right number of rows. Would you import it?

In this test, changing one amount from \$70 to \$69 and the other from \$24 to \$25 left the sum unchanged. Checking quantity times unit price caught the mismatch on the first row.

Here’s a small experiment you can run locally. The source is a one-page workshop quote with a ruled table and a printed total below the grid. The total gives us an independent check. Including it as another line item would double the order value.

## Get the test file

Download the [Python examples and synthetic PDFs on GitHub](https://github.com/blacknight1982/idcloud-pdf-api-examples) using **Code → Download ZIP**. Copy only `quote.pdf` into a fresh folder so you can compare your output with the repository’s original `quote.csv` later.

Use Python 3.10 or newer. Install the version used in this test in a virtual environment.

```bash
python -m pip install pdfplumber==0.11.9
```

## Read the grid and write the CSV

Save the following as `extract.py`. Run it from the folder with the PDF. The sample has exactly one table on page one. If a layout change introduces another table, the script stops before choosing one.

```python
import csv
from pathlib import Path
import pdfplumber

with pdfplumber.open("quote.pdf") as pdf:
    tables = pdf.pages[0].extract_tables()
if len(tables) != 1:
    raise ValueError("Review the table boundaries")
header, *rows = tables[0]
if header != ["Item", "Qty", "Unit price", "Amount"]:
    raise ValueError("Check the header before mapping it")
with Path("quote.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["item", "qty", "unit_price", "amount"])
    writer.writerows(rows)
```

Run `python extract.py`. The resulting file matched the recorded API response byte for byte on this sample.

```csv
item,qty,unit_price,amount
Birch panel,2,35.00,70.00
Oak trim,3,8.00,24.00
```

The CSV starts with a UTF-8 byte order mark. Decoding it with `utf-8-sig` keeps that mark out of the first column name. Using `csv.writer` also handles a future item name like “Oak trim, natural” without splitting it into two columns.

## Check the arithmetic before import

Save this as `validate.py` and run `python validate.py`. It prints `94.00` for the unmodified quote. The two expected rows and printed total come from the original PDF. For another document, supply its own reference values.

```python
import csv
import io
from decimal import Decimal
from pathlib import Path

def validate(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    if reader.fieldnames != ["item", "qty", "unit_price", "amount"]:
        raise ValueError("Unexpected columns")
    rows = list(reader)
    if len(rows) != 2:
        raise ValueError("Expected two line items")
    total = Decimal("0")
    for row in rows:
        if None in row or not all(row.values()):
            raise ValueError("Missing or extra cell")
        amount = Decimal(row["amount"])
        if Decimal(row["qty"]) * Decimal(row["unit_price"]) != amount:
            raise ValueError("Check " + row["item"])
        total += amount
    if total != Decimal("94.00"):
        raise ValueError("Total differs from the printed quote")
    return total

if __name__ == "__main__":
    print(validate(Path("quote.csv").read_bytes()))
```

## Try breaking it

Change just the final column to 69.00 and 25.00. Run the validator again. It stops at `Check Birch panel` because two panels at \$35 each cost \$70. Restore the original with `python extract.py`.

Four more edits show what each check catches.

| Change to the original CSV | First check that fails |
| --- | --- |
| Remove the oak trim row | Row count |
| Append a third row for the printed total | Row count |
| Rename the amount column to price | Header |
| Change the oak trim quantity to 4 and its amount to 32.00 | Document total (102.00 instead of 94.00) |

These checks assume exact multiplication and no discounts. An incorrect item description could still pass. A scan without selectable text needs OCR before this approach can work.

## Compare the hosted result

I run IDCloud PDF to Structured Data. To compare the hosted endpoint with the local extraction, [try the free BASIC plan on RapidAPI](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/pricing). Check current usage limits and bandwidth charges before subscribing.

**Privacy** — Use only synthetic, public or fully redacted documents you have permission to share. RapidAPI logs may include filenames, PDF content and returned data, and providers can view them.

From the unzipped repository root, run `python pdf_to_csv.py` for a free offline replay or `python pdf_to_csv.py --live` for one request to `POST /v1/tables.csv?table=1`. The live example prompts for your key from the [RapidAPI Playground](https://rapidapi.com/blacknight1982/api/idcloud-pdf-to-structured-data/playground) and writes `output/quote.csv`. Copy that file beside `validate.py` and rerun the checks.

*This article was prepared with AI assistance.*
