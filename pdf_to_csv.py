"""Extract the first ruled table and reconcile the line items."""
import csv
from decimal import Decimal
import io
from client import fetch, save

data, _ = fetch("tables.csv?table=1", "quote.pdf", "quote.csv")
text = data.decode("utf-8-sig")
print(text)
rows = list(csv.DictReader(io.StringIO(text)))
if len(rows) != 2 or sum(Decimal(r["amount"]) for r in rows) != Decimal("94.00"):
    raise SystemExit("Check the line items against the original quote.")
save("quote.csv", data)
