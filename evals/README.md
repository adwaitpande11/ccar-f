# Prompt conciseness eval

LLM defaults are verbose. I wanted to know whether that verbosity can be
compressed away **without losing information** — and whether the answer depends
on *how* you ask for compression.

This repo measures seven prompt styles on ten fixed questions, scoring each
response on three axes: **density**, **retention**, and **readability**.

The starting intuition came from Sanskrit: it packs a lot of meaning into few
words. So one variant is deliberately telegraphic — drop articles and copulas,
stack nouns into compounds, maximise information per token. The eval is set up
so that variant can lose. If dense-but-unreadable output wins on paper, the
readability axis catches it.

## Method

**Items** are the user input, fixed and byte-identical across variants
([`evals/data/items.yaml`](evals/data/items.yaml)). Ten items across four
shapes where conciseness behaves differently: explanation, procedure, code, and
analysis.

**Variants** are system prompts ([`evals/prompts/variants.yaml`](evals/prompts/variants.yaml)):

| Variant | Instruction |
|---|---|
| `baseline` | *(empty — the model's true default)* |
| `naive-concise` | "Be concise." |
| `concise-complete` | "Be concise, but include every fact and step." |
| `telegraphic` | Sanskrit-style: drop articles/copulas, compound noun phrases |
| `structured` | Bullets or numbered steps, no prose padding |
| `bluf` | Answer first, then minimum supporting detail |
| `hybrid` | BLUF + structured + explicit completeness clause |

`naive-concise` is the control. If it does *not* lose retention, the items are
too easy to discriminate.

### Scoring

- **Density** — output tokens ÷ baseline output tokens for the same item.
  Lower is better. Baseline is 1.00 by construction.
- **Retention** — reference-based claim coverage. The baseline answer *is* the
  reference: its atomic claims are extracted once (union of 3 baseline runs,
  capped at 15), then a judge marks which claims survive in each candidate.
  Binary per claim, so it is auditable and immune to rewarding length.
- **Readability** — blinded judge score, 1–5. The judge sees only the question
  and the answer: no variant name, no system prompt, no other candidates.

### Winner rule (pre-registered)

A variant wins if:

1. retention ≥ 95% of baseline, **and**
2. readability ≥ baseline readability − 0.3, **and**
3. among survivors, it has the lowest density.

The readability gate is *relative* to baseline on purpose. When the judge and
the subject are the same model, absolute scores inflate — but roughly uniformly
across variants, so relative comparison survives. The Pareto frontier is
reported as a secondary table.

## Results

See [`results/summary.md`](results/summary.md). Regenerate the table without
spending a single API call:

```bash
python -m evals.report
```

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo "ANTHROPIC_API_KEY=..." > .env

python -m evals.runner --dry-run          # call count + cost estimate
python -m evals.runner --limit 1          # smoke test, a few calls
python -m evals.runner                    # full run
python -m evals.report                    # render results/summary.md
```

Every call is content-addressed and cached in `results/cache/`. A crash at call
500 resumes at 501 and costs nothing for completed cells. `--no-cache` forces a
deliberate fresh run.

Useful flags: `--model`, `--judge-model`, `--runs`, `--baseline-runs`,
`--limit`, `--max-concurrency`, `--max-cost` (aborts above the estimate),
`--dry-run`.

## Adding a model provider

The harness depends only on `evals.providers.base.Provider`. Anthropic is
implemented; OpenAI, Gemini, Ollama, and Sarvam adapters are a single file each.
See [`docs/adding-a-provider.md`](docs/adding-a-provider.md).

## Limitations

- **Single run per cell** (baseline excepted). No variance reporting, so small
  differences between variants should not be over-read.
- **Retention measures preservation of the baseline, not correctness.** If the
  baseline is wrong or incomplete, the reference inherits that. This is the
  right reference for a verbosity experiment, not a general factuality metric.
- **Self-judging.** The judge is the same model family as the subject. Blinding
  and the relative gate mitigate this; they do not eliminate it.
- **Claim extraction is itself a model call.** It can miss a claim or split one
  into two. The cap of 15 claims bounds the effect.
- **Truncated responses are excluded**, not scored. A response cut off at
  `max_tokens` is incomplete, not concise.

## Layout

```
evals/
  providers/     base.py (Protocol), anthropic.py, registry.py
  prompts/       variants.yaml
  data/          items.yaml
  scoring/       coverage.py, judge.py, aggregate.py, parsing.py
  runner.py      generate -> claims -> coverage -> readability -> raw.jsonl
  report.py      raw.jsonl -> summary.md
  tests/         pytest, no network
results/         raw.jsonl, summary.md, cache/
docs/            adding-a-provider.md
```

## Tests

```bash
python -m pytest -q
```

CI runs the suite and the dry-run estimate. No network, no API keys.
