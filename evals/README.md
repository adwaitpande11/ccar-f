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

Full table: [`results/summary.md`](results/summary.md). Haiku, 10 items, 1 run
per variant (baseline 3 runs), 460 calls, ~$0.44.

| Variant | Density | Retention | Readability |
|---|---|---|---|
| BLUF | **0.24** | 26% | 4.80 |
| Structured | 0.45 | 37% | 4.50 |
| Telegraphic | 0.47 | 47% | **3.40** |
| Hybrid | 0.64 | 46% | 4.60 |
| Naive concise | 0.65 | 43% | 5.00 |
| Baseline | 1.00 | 72% | 4.77 |
| Concise but complete | 1.36 | 65% | 4.50 |

**No variant passed both gates.** Every compressed variant lost too much
information. The headline finding is not "which prompt won" but that **the
compression is not free**: at 0.24x tokens, BLUF keeps only 26% of the
baseline's claims.

Three things worth noting:

1. **The Sanskrit hypothesis lost.** Telegraphic is the second-densest variant
   (0.47x) but scores 3.40/5 on readability — 1.37 below baseline, well past
   the 0.3 margin. Dense-but-decodable is a real cost, and the readability axis
   caught it. This is exactly the failure mode the eval was built to detect.
2. **"Be concise" is not a free lunch.** Naive concise cuts 35% of tokens and
   loses 29 points of retention. The control behaved as designed.
3. **"Concise but complete" made things worse.** It is 36% *longer* than
   baseline. Asking for completeness explicitly caused the model to enumerate
   more, not compress. A prompt can backfire.

Baseline retention is 72%, not 100%, because each baseline run is scored
against the union of all three runs — no single sample covers everything. The
gate is therefore relative, as designed.

### Metric validation

Scoring an answer against claims extracted from *itself* yields 96.6%
coverage, so the judge is not systematically under-counting. The residual 3.4%
is the extractor splitting one assertion into two.

Regenerate the table without spending a single API call:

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
  differences between variants should not be over-read. Baseline per-run
  retention ranged 0.51–0.85 on the same item, which is the scale of noise.
- **Retention measures preservation of the baseline, not correctness.** If the
  baseline is wrong or incomplete, the reference inherits that. This is the
  right reference for a verbosity experiment, not a general factuality metric.
- **Self-judging.** The judge is the same model family as the subject. Blinding
  and the relative gate mitigate this; they do not eliminate it.
- **Claim extraction is itself a model call.** It can miss a claim or split one
  into two. Self-coverage of 96.6% bounds the effect.
- **Thinking is disabled for every call.** Adaptive thinking triggers on some
  prompts and not others, and its tokens are invisible to the reader. Left on,
  it would make density non-comparable across variants and could consume the
  whole token budget.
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
