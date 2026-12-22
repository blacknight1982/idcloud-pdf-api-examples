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
