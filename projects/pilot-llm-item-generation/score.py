"""Pilot step 2: score the reader responses against the key.

Run after readers fill in responses.csv:  python3 score.py
"""
import csv
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    key = {r["item_id"]: r for r in csv.DictReader(open(HERE / "key.csv"))}
    rows = [r for r in csv.DictReader(open(HERE / "responses.csv"))
            if r["answer_line"].strip()]

    stats = {}
    for r in rows:
        k = key[r["item_id"]]
        d = stats.setdefault(k["version"], {
            "err_n": 0, "caught": 0, "clean_n": 0, "false_alarm": 0, "secs": [],
        })
        ans = int(r["answer_line"])
        if k["has_error"] == "True":
            d["err_n"] += 1
            d["caught"] += int(ans == int(k["error_line"]))
        else:
            d["clean_n"] += 1
            d["false_alarm"] += int(ans != 0)
        if r["seconds"].strip():
            d["secs"].append(float(r["seconds"]))

    print(f"Responses scored: {len(rows)}")
    for version in ("plain", "checked"):
        d = stats.get(version)
        if not d:
            print(f"{version}: no responses")
            continue
        det = d["caught"] / d["err_n"] if d["err_n"] else float("nan")
        fa = d["false_alarm"] / d["clean_n"] if d["clean_n"] else float("nan")
        med = statistics.median(d["secs"]) if d["secs"] else float("nan")
        print(f"{version:8s} errors={d['err_n']:2d} detected={d['caught']:2d} "
              f"detection={det:.0%}  false alarms={fa:.0%}  median seconds={med:.0f}")
    print("Small pilot: report counts with the rates, and do not claim significance.")


if __name__ == "__main__":
    main()
