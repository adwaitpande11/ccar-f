# Results

Winner rule: retention >= 95% of baseline, readability >= baseline - 0.3, then lowest density.

| Variant | Density | Retention | Readability | Items |
|---|---|---|---|---|
| BLUF (answer first) | 0.24 | 26% | 4.80 | 10 |
| Structured | 0.45 | 37% | 4.50 | 10 |
| Telegraphic (Sanskrit-style) | 0.47 | 47% | 3.40 | 10 |
| Hybrid (BLUF + structured + completeness) | 0.64 | 46% | 4.60 | 10 |
| Naive concise | 0.65 | 43% | 5.00 | 10 |
| Baseline (no instruction) | 1.00 | 72% | 4.77 | 10 |
| Concise but complete | 1.36 | 65% | 4.50 | 10 |

**No variant passed both gates.** Every compressed variant lost too much information or readability. That is a result, not a failure.

## Pareto frontier

Variants not dominated on all three axes:

- `bluf` -- density 0.24, retention 26%, readability 4.80
- `structured` -- density 0.45, retention 37%, readability 4.50
- `telegraphic` -- density 0.47, retention 47%, readability 3.40
- `hybrid` -- density 0.64, retention 46%, readability 4.60
- `naive-concise` -- density 0.65, retention 43%, readability 5.00
- `baseline` -- density 1.00, retention 72%, readability 4.77

## Baseline reference

Baseline density is 1.00 by construction. Baseline retention 72%, readability 4.77.
