"""Pilot step 1: generate worked solutions, build a version with one known error for each,
and assign each reader a balanced set of items. Readers never see the key.

Run from the pilot folder:  python3 make_items.py
Requires Ollama running locally with the model below.
"""
import csv
import json
import re
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "qwen2.5"
OLLAMA = "http://localhost:11434/api/generate"
N_READERS = 6

PROBLEMS = [
    ("3x + 5 = 20", 5),
    ("2x - 7 = 11", 9),
    ("4(x - 2) = 12", 5),
    ("5x + 3 = 2x + 15", 4),
    ("x/3 + 4 = 10", 18),
    ("6 - 2x = 14", -4),
    ("7x - 4 = 3x + 8", 3),
    ("2(3x + 1) = 4x + 10", 4),
    ("(x + 6)/2 = 7", 8),
    ("3(x - 4) + 2 = 11", 7),
    ("9 - x = 2x - 3", 4),
    ("0.5x + 3 = 8", 10),
]

PROMPTS = {
    "plain": (
        "Solve the equation {eq} for x. Write each step on its own numbered line. "
        "Use at most 8 steps. End with a line that starts with Answer. Do not use markdown."
    ),
    "checked": (
        "Solve the equation {eq} for x. Write each step on its own numbered line. "
        "After each step, add a line starting with Check that verifies the step. "
        "Use at most 8 steps. End with a line that starts with Answer. Do not use markdown."
    ),
}

def generate(prompt):
    body = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["response"]

def clean_lines(text):
    lines = [l.strip() for l in text.splitlines()]
    return [l for l in lines if l and not l.startswith("```")]

def inject_error(lines):
    """Return (new_lines, error_line) with one arithmetic error added, or (None, None).
    The error changes the last number on a numbered step that has an equals sign."""
    step_idx = [
        i for i, l in enumerate(lines)
        if re.match(r"^\d+[.)]", l) and "=" in l and not l.lower().startswith("answer")
    ]
    for i in step_idx[1:] + step_idx[:1]:
        nums = list(re.finditer(r"\d+(?:\.\d+)?", lines[i]))
        if len(nums) < 2:
            continue
        new = list(lines)
        m = nums[-1]
        val = float(m.group())
        repl = str(int(val) + 1) if val.is_integer() else str(round(val + 1, 2))
        new[i] = new[i][:m.start()] + repl + new[i][m.end():]
        return new, i + 1
    return None, None

def has_error(pid, reader):
    """Balanced across readers and problems: about half of each reader's items have an error."""
    return ((pid - 1) // 2 + reader) % 2 == 0

def version_for(pid, reader):
    """Each reader sees each problem once, in plain or checked form, alternating."""
    return "plain" if (pid + reader) % 2 == 0 else "checked"

def main():
    (HERE / "packets").mkdir(exist_ok=True)

    variants = {}
    for pid, (eq, _) in enumerate(PROBLEMS, start=1):
        for version in ("plain", "checked"):
            clean = clean_lines(generate(PROMPTS[version].format(eq=eq)))
            bad, err_line = inject_error(clean)
            if bad is None:
                print(f"WARNING: no injectable step in problem {pid} ({version}); edit or rerun.")
            variants[(pid, version)] = {"clean": clean, "bad": bad, "err_line": err_line}
            print(f"problem {pid:2d} {version:8s} injectable={bad is not None}")

    key_rows = []
    for reader in range(1, N_READERS + 1):
        for pid, (eq, _) in enumerate(PROBLEMS, start=1):
            version = version_for(pid, reader)
            v = variants[(pid, version)]
            err = has_error(pid, reader) and v["bad"] is not None
            shown = v["bad"] if err else v["clean"]
            key_rows.append({
                "item_id": f"{reader}-{pid}",
                "reader": reader,
                "problem_id": pid,
                "equation": eq,
                "version": version,
                "has_error": err,
                "error_line": v["err_line"] if err else "",
                "shown_lines": json.dumps(shown),
            })

    fields = ["item_id", "reader", "problem_id", "equation", "version",
              "has_error", "error_line", "shown_lines"]
    with open(HERE / "key.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(key_rows)

    for reader in range(1, N_READERS + 1):
        out = [
            f"# Pilot reader {reader}",
            "",
            "For each worked solution, write the number of the FIRST line that is wrong.",
            "Write 0 if every line is correct. Record the seconds you spent on the item.",
            "Enter your answers in responses.csv using the item id (for example 1-3).",
            "",
        ]
        for row in (r for r in key_rows if r["reader"] == reader):
            out.append(f"## Item {row['item_id']}")
            out.append(f"Equation: {row['equation']}")
            for n, line in enumerate(json.loads(row["shown_lines"]), start=1):
                out.append(f"[{n}] {line}")
            out.append("")
        (HERE / "packets" / f"reader_{reader}.md").write_text("\n".join(out))

    with open(HERE / "responses.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "answer_line", "seconds"])
        for row in key_rows:
            w.writerow([row["item_id"], "", ""])

    n_err = sum(1 for r in key_rows if r["has_error"])
    print(f"\nDone. {len(key_rows)} items for {N_READERS} readers; {n_err} contain an error.")
    print(f"Reader packets: {HERE / 'packets'}/reader_1.md to reader_{N_READERS}.md")
    print("Do not share key.csv with readers.")

if __name__ == "__main__":
    main()
