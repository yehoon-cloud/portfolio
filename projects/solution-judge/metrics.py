"""Metrics for comparing the judge with the key and with human labels."""
from collections import Counter

def cohens_kappa(a, b):
    """Cohen's kappa for two equal-length lists of labels."""
    if len(a) != len(b) or not a:
        raise ValueError("need two non-empty lists of equal length")
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    count_a, count_b = Counter(a), Counter(b)
    expected = sum(count_a[k] * count_b.get(k, 0) for k in count_a) / (n * n)
    if expected == 1:
        return 1.0
    return (observed - expected) / (1 - expected)

def majority(values):
    """Most common non-None value; ties go to the smaller value. None if nothing valid."""
    valid = [v for v in values if v is not None]
    if not valid:
        return None
    counts = Counter(valid)
    top = max(counts.values())
    return min(v for v, c in counts.items() if c == top)

def summarize(truth, runs):
    """truth: {item_id: {"has_error": bool, "error_line": int}}
    runs:  {item_id: [first_wrong_line or None, ...]} from the judge.

    Returns a dict of metrics. Items with no valid judgment are counted as unscored.
    """
    scored, unscored = {}, 0
    for item_id, meta in truth.items():
        pred = majority(runs.get(item_id, []))
        if pred is None:
            unscored += 1
            continue
        scored[item_id] = pred

    errors = [i for i in scored if truth[i]["has_error"]]
    clean = [i for i in scored if not truth[i]["has_error"]]
    flagged_truth = [truth[i]["has_error"] for i in scored]
    flagged_pred = [scored[i] > 0 for i in scored]

    localized = sum(scored[i] == truth[i]["error_line"] for i in errors)
    detected = sum(scored[i] > 0 for i in errors)
    false_pos = sum(scored[i] > 0 for i in clean)
    correct = sum(
        (scored[i] == truth[i]["error_line"]) if truth[i]["has_error"] else (scored[i] == 0)
        for i in scored
    )

    multi = [i for i in truth if len([v for v in runs.get(i, []) if v is not None]) >= 2]
    stable = sum(len(set(v for v in runs[i] if v is not None)) == 1 for i in multi)

    return {
        "scored": len(scored),
        "unscored": unscored,
        "accuracy_exact": correct / len(scored) if scored else None,
        "detection_rate": detected / len(errors) if errors else None,
        "localization_rate": localized / len(errors) if errors else None,
        "false_positive_rate": false_pos / len(clean) if clean else None,
        "kappa_vs_key_flagged": cohens_kappa(flagged_truth, flagged_pred) if scored else None,
        "consistency": stable / len(multi) if multi else None,
        "n_error_items": len(errors),
        "n_clean_items": len(clean),
    }
