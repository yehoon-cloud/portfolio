# LLM Item Generation Pilot

A pilot study on whether people can catch errors in algebra solutions written by a local language model.

## How it works

1. `make_items.py` asks a local model (qwen2.5 via Ollama) for worked solutions to linear equations.
2. It plants one known error in some solutions and writes the answer key to `key.csv`.
3. Readers get packets without the key and mark the first wrong line.
4. `score.py` compares their answers with the key.

## Running it

```bash
python3 make_items.py     # needs Ollama running locally
python3 score.py          # after readers fill in responses.csv
```

The key, packets, and responses are not included, because sharing the key would spoil the study. This is a six-reader pilot, so do not read the results as statistically significant.
