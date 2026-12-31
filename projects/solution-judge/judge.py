"""LLM-as-judge for worked algebra solutions, using a local model through Ollama.

For each solution the judge names the FIRST line that is wrong (0 if none).
Each item is judged several times at a non-zero temperature, so the results
also show how consistent the judge is.

Usage:
    python3 judge.py --model qwen2.5 --runs 3 --temperature 0.7
"""
import argparse
import csv
import json
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OLLAMA_URL = "http://localhost:11434/api/generate"

RUBRIC = """You are checking a worked solution to a linear equation.
Each numbered line is one step. Find the FIRST line that is mathematically wrong
or does not follow from the line before it. Ignore wording and style.
If every line is correct, answer 0.

Equation: {equation}
{lines}

Reply with JSON only, in this form:
{{"reasoning": "<brief check of each step>", "first_wrong_line": <integer, 0 if none>}}"""


def build_prompt(equation, lines):
    numbered = "\n".join(f"[{i}] {line}" for i, line in enumerate(lines, start=1))
    return RUBRIC.format(equation=equation, lines=numbered)


def parse_judgment(raw, n_lines):
    """Return first_wrong_line as an int in 0..n_lines, or None if the reply is unusable."""
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        value = int(json.loads(raw[start:end + 1])["first_wrong_line"])
    except (ValueError, KeyError, TypeError):
        return None
    return value if 0 <= value <= n_lines else None


def ask_model(model, prompt, temperature, timeout=180):
    body = json.dumps({
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": temperature},
    }).encode()
    req = urllib.request.Request(OLLAMA_URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())["response"]


def load_items(path=DATA / "key.csv"):
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            yield {
                "item_id": row["item_id"],
                "equation": row["equation"],
                "lines": json.loads(row["shown_lines"]),
                "has_error": row["has_error"] == "True",
                "error_line": int(row["error_line"]) if row["error_line"] else 0,
            }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--limit", type=int, default=None, help="judge only the first N items")
    args = ap.parse_args()

    DATA.mkdir(exist_ok=True)
    out_path = DATA / "judge_runs.jsonl"
    items = list(load_items())
    if args.limit:
        items = items[:args.limit]

    with open(out_path, "w") as out:
        for n, item in enumerate(items, start=1):
            prompt = build_prompt(item["equation"], item["lines"])
            for run in range(1, args.runs + 1):
                started = time.time()
                try:
                    raw = ask_model(args.model, prompt, args.temperature)
                except OSError as err:
                    raw = f"ERROR: {err}"
                pred = parse_judgment(raw, len(item["lines"]))
                out.write(json.dumps({
                    "item_id": item["item_id"],
                    "run": run,
                    "first_wrong_line": pred,
                    "seconds": round(time.time() - started, 2),
                    "raw": raw,
                }) + "\n")
            print(f"[{n}/{len(items)}] item {item['item_id']} judged {args.runs} time(s)", flush=True)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
