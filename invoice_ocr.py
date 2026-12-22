"""Compare invoice fields with the synthetic Orchard Supply scan."""
import json
from client import fetch, save

data, live = fetch("invoice?lang=en", "invoice-scan.pdf", "invoice-fields.json")
result = json.loads(data)
fields = result["fields"] if live else result
print(json.dumps(fields, indent=2))
if live:
    print("Total evidence:", result.get("evidence", {}).get("total"))
    save("invoice.json", data)
else:
    save("invoice-fields.json", data)
expected = {"invoice_number": "4827", "invoice_date": "2026-10-15",
            "currency": "USD", "total": "147.50", "subtotal": None, "tax": None}
if any(k not in fields or fields[k] != v for k, v in expected.items()):
    raise SystemExit("Review the output against invoice-scan.pdf before using it.")
