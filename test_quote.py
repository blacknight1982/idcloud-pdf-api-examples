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
