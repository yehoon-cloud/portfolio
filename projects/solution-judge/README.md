# Solution Judge

Can a local language model find the first wrong line in an AI-generated algebra solution? This project compares a model judge with the pilot's human readers on the same 72 solutions.

Secondary analysis of [the pilot](../pilot-llm-item-generation).

## Results

| | Readers | Judge |
|---|---|---|
| Detection (flagged some line in an error item) | 100% | 94% |
| Exact line | 82% | 73% |
| False positives (flagged a correct solution) | 23% | 38% |
| Agreement with key (kappa) | 0.75 | 0.54 |

On plain solutions the judge had no false positives. On checked solutions it flagged 71% of correct answers, against 24% for readers. With 36 items per version, these differences are not statistically significant.

## Files

- `judge.py`: asks the model for the first wrong line, three times per item
- `metrics.py`: scoring functions
- `evaluate.py`: scores the judge against the key
- `compare_readers.py`: compares the judge with the pilot readers
- `tests/`: unit tests

## Running it

The data is not included. It is available on request.

```bash
python3 -m unittest discover -s tests
python3 judge.py --model qwen2.5 --runs 3 --temperature 0.7
python3 evaluate.py
python3 compare_readers.py
```

The model and data limits: the key may miss real errors in "clean" solutions, the judge is a single small model, and position and length bias were not tested.
