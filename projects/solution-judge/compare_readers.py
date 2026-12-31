"""Compare the pilot's human readers with the judge on the same 72 items.

Human answers come from the pilot's responses.csv (one reader per item).
Each item is scored against the key, and the judge and readers are compared
item by item.
"""
import csv

from judge import load_items, DATA
from evaluate import load_runs
from metrics import summarize, cohens_kappa, majority

PILOT_RESPONSES = DATA / "responses.csv"

def load_readers(path=PILOT_RESPONSES):
    with open(path, newline="") as f:
        return {r["item_id"]: [int(r["answer_line"])] for r in csv.DictReader(f)
                if r["answer_line"].strip() != ""}

def line(name, s):
    fmt = lambda v: "n/a" if v is None else f"{v:.2f}"
    print(f"{name:10s} detection {fmt(s['detection_rate'])}  localization {fmt(s['localization_rate'])}  "
          f"false positive {fmt(s['false_positive_rate'])}  accuracy {fmt(s['accuracy_exact'])}  "
          f"kappa vs key {fmt(s['kappa_vs_key_flagged'])}")

def main():
    items = list(load_items())
    truth = {i["item_id"]: {"has_error": i["has_error"], "error_line": i["error_line"]} for i in items}
    readers = load_readers()
    judge = load_runs()

    print(f"Items: {len(items)}; reader answers: {len(readers)}")
    line("readers", summarize(truth, readers))
    line("judge", summarize(truth, judge))

    ids = [i for i in truth if i in readers and majority(judge.get(i, [])) is not None]
    rflag = [readers[i][0] > 0 for i in ids]
    jflag = [majority(judge[i]) > 0 for i in ids]
    print(f"\nFlag agreement, readers vs judge: kappa {cohens_kappa(rflag, jflag):.2f}, "
          f"agree on {sum(a == b for a, b in zip(rflag, jflag)) / len(ids):.0%} of items")

    both_miss = sum(1 for i in ids if truth[i]["has_error"] and readers[i][0] == 0 and majority(judge[i]) == 0)
    both_catch = sum(1 for i in ids if truth[i]["has_error"] and readers[i][0] > 0 and majority(judge[i]) > 0)
    only_judge = sum(1 for i in ids if truth[i]["has_error"] and readers[i][0] == 0 and majority(judge[i]) > 0)
    only_readers = sum(1 for i in ids if truth[i]["has_error"] and readers[i][0] > 0 and majority(judge[i]) == 0)
    print(f"Error items: both caught {both_catch}, both missed {both_miss}, "
          f"judge only {only_judge}, readers only {only_readers}")

    with open(DATA / "key.csv", newline="") as f:
        version = {r["item_id"]: r["version"] for r in csv.DictReader(f)}
    print("\nBy presentation version (readers / judge)")
    for v in ("plain", "checked"):
        vids = [i for i in ids if version[i] == v]
        t = {i: truth[i] for i in vids}
        print(f"  {v}:")
        line("  readers", summarize(t, {i: readers[i] for i in vids}))
        line("  judge", summarize(t, {i: judge[i] for i in vids}))

if __name__ == "__main__":
    main()
