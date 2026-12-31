"""Score the judge against the key."""
import json

from judge import load_items, DATA
from metrics import summarize


def load_runs(path=DATA / "judge_runs.jsonl"):
    runs = {}
    with open(path) as f:
        for line in f:
            rec = json.loads(line)
            runs.setdefault(rec["item_id"], []).append(rec["first_wrong_line"])
    return runs


def fmt(value):
    return "n/a" if value is None else f"{value:.2f}"


def main():
    truth = {i["item_id"]: {"has_error": i["has_error"], "error_line": i["error_line"]} for i in load_items()}
    runs = load_runs()

    s = summarize(truth, runs)
    print("Judge vs key (all items)")
    print(f"  scored items           {s['scored']} (unscored: {s['unscored']})")
    print(f"  exact accuracy         {fmt(s['accuracy_exact'])}")
    print(f"  detection rate         {fmt(s['detection_rate'])}  (flagged some line, error items: {s['n_error_items']})")
    print(f"  localization rate      {fmt(s['localization_rate'])}  (flagged the exact planted line)")
    print(f"  false positive rate    {fmt(s['false_positive_rate'])}  (flagged a correct solution, clean items: {s['n_clean_items']})")
    print(f"  kappa (flag vs key)    {fmt(s['kappa_vs_key_flagged'])}")
    print(f"  run-to-run consistency {fmt(s['consistency'])}")


if __name__ == "__main__":
    main()
