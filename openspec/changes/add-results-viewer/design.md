# Design

## Context

See `proposal.md` - Why. Constraints that shape the approach:

- `results/raw.jsonl` is the committed results file: one record per
  item/variant/run, with response text making up most of its size.
- Records carry `item_id`, `category`, `variant_id`, `run`, `provider`, `model`,
  `input_tokens`, `output_tokens`, `density`, `truncated`, `text`, `retention`,
  `readability`, `readability_reason`.
- Records do **not** carry the item prompt or a human-readable variant label.
  Both live in `evals/data/items.yaml` and `evals/prompts/variants.yaml`.
- Baseline has 3 runs per item; every other variant has 1. These counts are
  properties of the current run, not of the viewer: a future run may have
  different items, variants, runs, or model.
- Response text contains Markdown: code fences, bullets, bold spans,
  inline-code spans, tables, nested bullets, and italic spans. No links and no
  blockquotes.
- Response text contains literal angle-bracket placeholders (`<token>`, `<ID>`)
  inside inline code.
- The repo has no frontend, no build step, and no JavaScript tooling.

## Goals / Non-Goals

**Goals:**

- A single HTML file that works with no build step and no server-side code.
- Reusable across results files: adding Sonnet, Opus, or another provider later
  requires no viewer change.
- Correct rendering of the Markdown constructs actually present in the data.
- No execution of model-authored markup.

**Non-Goals:**

- Editing, annotating, or re-scoring results in the browser.
- Charts or aggregate dashboards. The reader is for reading; `summary.md` and
  the scatter plot remain the aggregate view.
- Live re-running of the eval from the browser.
- Multi-file results merging or diffing across models.

## Decisions

### Decision: Client-side Markdown parsing with a vendored parser

Parse Markdown in the browser using a vendored copy of `marked` (v18.4.1, UMD
build, ~60 KB, MIT). Vendored rather than CDN-loaded so the file works offline
and the repo has no runtime third-party dependency.

Alternatives considered:

- **Pre-render at build time** (Python `markdown` → HTML in the JSON). Smaller
  runtime, no parser in the browser, no XSS surface. Rejected because it makes
  the viewer a fixed artifact: it could not open a results file produced later
  without re-running a build step, which defeats the reusability goal.
- **Hand-rolled parser.** Rejected: 6 tables and 25 nested bullets are exactly
  where a custom parser breaks, and a broken renderer would make the
  readability scores unverifiable.
- **CDN-loaded `marked`.** Rejected: breaks offline, and a portfolio artifact
  that fails without network is a poor artifact.

### Decision: Escape HTML before parsing, and sanitize after

Two layers, because the data contains both literal angle brackets and
model-authored markup:

1. Escape `&`, `<`, `>` in the raw response text before handing it to `marked`.
   This makes `<token>` render as text instead of being swallowed as an unknown
   tag.
2. Sanitize the parser output with a vendored DOMPurify (v3.5.1, ~31 KB,
   Apache-2.0) before inserting it into the DOM.

Escaping alone is insufficient because `marked` can still emit raw HTML from
Markdown constructs; sanitizing alone is insufficient because it would strip the
literal `<token>` text the model actually wrote. Both are needed.

Alternative considered: configure `marked` with `sanitize: true`. That option
was removed in modern `marked`; DOMPurify is the supported path.

### Decision: Resolve prompts and labels from a generated metadata sidecar

The viewer cannot show the question without the prompt, and cannot label a
variant without its human-readable name. Both live in YAML, which the browser
cannot read without a third vendored library.

A small command emits `results/meta.json` from the two YAML files:

```json
{
  "items":    { "explain-vector-db": { "prompt": "...", "category": "explanation" } },
  "variants": { "bluf": { "label": "BLUF (answer first)" } }
}
```

The viewer fetches it alongside the results file and joins on `item_id` and
`variant_id`.

Alternatives considered:

- **Inline `prompt` and `variant_label` into every record.** Rejected: it
  duplicates the same prompt once per variant per item, and couples run output
  to eval metadata. The metadata describes the eval definition, not the run, so
  it belongs in a separate artifact that stays stable across models and runs.
- **Vendor a YAML parser and read the YAML directly.** Rejected: a third
  library, and it couples the viewer to the YAML file layout rather than to a
  small stable contract.
- **Require the sidecar.** Rejected: the viewer must stay usable against a
  results file whose metadata is unavailable, so the sidecar is optional and the
  viewer falls back to raw identifiers.

### Decision: Derive all structure from the loaded file

The viewer reads items, variants, and runs from the results file rather than
assuming counts. Nothing in the viewer may hardcode an item count, a variant
list, a run count, or a model name. This is what makes it work for a future run
with different items, extra variants, or another provider.

The only fixed knowledge is the record schema and the optional metadata
contract.

### Decision: Baseline run selector, not an aggregate

Baseline has 3 runs per item, and their retention varies materially — up to 14
points on `explain-vector-db` (0.85 vs 0.71 mean). Showing an aggregate score
next to a single run's text would make the header disagree with the evidence.

The viewer shows a run selector when more than one run exists, and displays the
selected run's own scores. The default selection is the run whose retention is
closest to the mean, so the default view is representative without being a
fabricated average.

### Decision: State in the URL fragment

Current item, variant, baseline toggle, and baseline run are encoded in the URL
fragment (`#item=...&variant=...&baseline=1&run=2`). This makes any view
linkable and shareable, and makes browser back/forward work without extra code.

Alternative considered: in-memory state only. Rejected because a portfolio
artifact benefits from linkable views, and the cost is a few lines.

### Decision: Serve over HTTP, document the constraint

Browsers block `fetch` of local files from `file://`. The viewer will be
documented as requiring `python -m http.server` (or GitHub Pages). A fallback
that inlines the JSON into the HTML is noted as an option but not built, since
it would make the file non-reusable.

## Risks / Trade-offs

- **Vendored parser drifts from upstream** → Pin the version in a comment at the
  top of each vendored file and record the version in the README. Updating is a
  deliberate act, not an automatic one.
- **~91 KB of vendored JavaScript in the repo** → Acceptable for a static
  artifact; both are permissively licensed and the licenses are preserved in the
  file headers.
- **Escaping then parsing can double-escape** → Test with the actual `<token>`
  and `<ID>` strings from the committed data, plus a fenced code block
  containing angle brackets.
- **Sanitizer strips something legitimate** → Verify every committed response
  renders without visible loss; the constructs inventory above is the checklist.
- **Sidecar and results file drift apart** → The sidecar is generated from the
  same YAML the runner reads, and the viewer degrades to raw identifiers when a
  key is missing rather than failing.
- **Baseline run selector adds UI complexity** → Only shown when a variant has
  more than one run, so it appears for baseline and nowhere else in the current
  data, and disappears entirely for a single-run variant.
- **GitHub shows committed HTML as source** → Document GitHub Pages as the
  publishing path and include a screenshot in the README.

## Migration Plan

1. Add the metadata sidecar generator and emit `results/meta.json`.
2. Add the viewer and vendored libraries.
3. Verify against the committed data.
4. Publish via GitHub Pages; add a README screenshot and link.

Rollback: the viewer is additive and touches no existing behavior. Removing the
viewer files and the generated sidecar restores the prior state.

## Open Questions

None that affect the specs, approach, or task breakdown.
