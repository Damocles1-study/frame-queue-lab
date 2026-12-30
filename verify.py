#!/usr/bin/env python3
"""Q28.1 • Offline cross-check with only the Python standard library.

Run in an extracted folder with Python 3.8+. A new JSON file goes beside
this script. This program never reads another file and never overwrites a receipt.
No accounts, dependencies, command line options, network, or persistent tasks.
"""
import json
from itertools import product
from pathlib import Path


def calculate(count, duration, capacity, finish_first):
    # All accepted jobs stay in order. A completion is already visible
    # at an arrival only under the finish-first convention.
    ends = []
    missing = []
    response = []
    for k in range(count):
        arrival = 8 + 10 * k
        if finish_first:
            live = sum(t > arrival for t in ends)
        else:
            live = sum(t >= arrival for t in ends)
        if live >= 1 + capacity:
            missing.append(k + 1)
            continue
        end = max(ends[-1] if ends else 0, arrival) + duration
        ends.append(end)
        response.append(end + 15 - 10 * k)
    rank = (95 * len(response) + 99) // 100
    return [len(response), sorted(response)[rank - 1], missing]


def evidence():
    rows = []
    totals = [0, 0, 0, 0]
    for n, ms, slots in product((3, 6, 10, 22, 24),
                                (10, 11, 12, 19, 20, 21, 25, 30, 40, 50),
                                (1, 2, 3, 4)):
        a = calculate(n, ms, slots, True)
        b = calculate(n, ms, slots, False)
        if a == b:
            category = 0
        elif a[0] != b[0]:
            category = 1
        elif a[1] != b[1]:
            category = 2
        else:
            category = 3
        totals[category] += 1
        rows.append([n, ms, slots] + a + b)
    return {"format": "Q28.1", "engine": "finish-py", "rows": rows}, totals


def main():
    result, groups = evidence()
    print("Q28.1 / finish-py / 200 pairs")
    print("same, count changed, P95 + IDs changed, only IDs changed:", groups)
    print("3 / 20 / 1", calculate(3, 20, 1, True), calculate(3, 20, 1, False))
    print("22 / 11 / 1", calculate(22, 11, 1, True), calculate(22, 11, 1, False))
    raw = json.dumps(result, separators=(",", ":")).encode("ascii")
    if len(raw) > 65536:
        raise SystemExit("Receipt too large.")
    for i in range(1, 101):
        file = Path(__file__).resolve().with_name("Q28-python-%02d.json" % i)
        try:
            with file.open("xb") as dest:
                dest.write(raw)
            print("Saved:", file.name)
            return
        except FileExistsError:
            continue
        except OSError:
            raise SystemExit("Use a writable extracted folder. No admin access is needed.")
    raise SystemExit("100 receipts already present. Use a fresh extracted folder.")


if __name__ == "__main__":
    main()
