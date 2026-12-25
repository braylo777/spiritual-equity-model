"""Checks of the public files. Usage: python3 tests/test_data.py"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def rows(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


words, labels, test = rows("words.csv"), rows("labels-4500.csv"), rows("test-900.csv")
by = {r["word"]: r for r in words}
assert len(words) == len(by) == 68847
assert len(labels) == 4500 and len(test) == 900
assert all(0 <= float(r["low"]) <= float(r["source"]) <= float(r["high"]) <= 0.75 for r in words)
assert sum(r["from"] == "labeled" for r in words) == 4500
for r in labels:
    assert abs(float(by[r["word"]]["source"]) - (float(r["reader_a"]) + float(r["reader_b"])) / 2) < 1e-4, r

y, v = [float(r["label"]) for r in test], [float(r["value"]) for r in test]
err = [abs(a - b) for a, b in zip(y, v)]
strong = [e for e, a in zip(err, y) if a >= 0.5]
high = [b for a, b in zip(y, v) if a == 0]
pairs = [(a > b) + (a == b) / 2 for a, p in zip(v, y) if p > 0 for b in high]
assert round(sum(err) / 900, 3) == 0.076
assert round(sum(strong) / len(strong), 3) == 0.172
assert round(sum(pairs) / len(pairs), 3) == 0.915
assert round(sum(b > 0.30 for b in high) / len(high), 3) == 0.011

page = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
assert page.count("UNTESTED") == 1
data = page.split("id=d>\n")[1].split("\n</script>")[0].split("\n")
assert [d.split("\t")[:2] for d in data] == [[r["word"], r["source"]] for r in words]
print("all checks pass")
