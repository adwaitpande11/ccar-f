# ccar-f

Learning the Anthropic SDK, then measuring it.

The numbered scripts are the learning path:

- [`1_hello_world.py`](1_hello_world.py) — first API call
- [`2_temperature.py`](2_temperature.py) — sampling parameters (disabled; see notes)
- [`3_tool_call.py`](3_tool_call.py) — tool use with a loop

The [`evals/`](evals/) package is the payoff: a prompt-conciseness eval that
measures whether LLM verbosity can be compressed away without losing
information. Start with [`evals/README.md`](evals/README.md).

## Read the results

The [`viewer/`](viewer/) is a single-page reader for the eval output: step
through items, switch variants, and read the rendered response with its scores.

![Results viewer](docs/images/viewer.png)

```bash
python -m http.server 8000
# open http://localhost:8000/viewer/index.html
```

See [`viewer/README.md`](viewer/README.md) for the record schema and how to open
a different results file.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=..." > .env

python -m evals.runner --dry-run
python -m pytest -q
```
