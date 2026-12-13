# Results viewer

A single-page reader for eval results. Step through items, switch variants, and
read the rendered model response with its scores.

![Viewer](docs/images/viewer.png)

## Run it

The viewer fetches its data, and browsers block `fetch` from `file://`. Serve
the repo root over HTTP:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/viewer/index.html>.

## Open a different results file

The viewer derives everything from the file it loads, so it works for any run of
the eval — more items, extra variants, a different model.

```
viewer/index.html?results=../results/raw.jsonl&meta=../results/meta.json
```

Both parameters are optional and default to the committed files. Point
`results` at any JSONL file with the record schema below.

## Record schema

One JSON object per line. Required fields:

| Field | Type | Meaning |
|---|---|---|
| `item_id` | string | Which item this response answers |
| `variant_id` | string | Which prompt variant produced it |
| `run` | number | Run index, for variants with multiple samples |
| `text` | string | The model's response, as Markdown |

Optional fields used when present: `density`, `retention`, `readability`,
`readability_reason`, `truncated`, `category`, `model`, `provider`,
`input_tokens`, `output_tokens`.

A record missing a required field is reported by line number and the reader does
not render.

## Metadata sidecar

Prompts and variant labels live in the eval definition, not in the results file.
Generate the sidecar from the YAML sources:

```bash
python -m evals.meta
```

This writes `results/meta.json`:

```json
{
  "items": {
    "explain-vector-db": {
      "prompt": "Explain what a vector database is...",
      "category": "explanation"
    }
  },
  "variants": {
    "bluf": { "label": "BLUF (answer first)" }
  }
}
```

The sidecar is **optional**. Without it, or when an entry is missing, the viewer
shows the raw `item_id` or `variant_id` and stays fully usable.

## Behaviour notes

- **Baseline runs.** When a variant has more than one run, a run selector
  appears. It defaults to the run whose retention is closest to the mean, and
  the header shows that run's own scores — never an average.
- **Truncated responses** are marked and their scores are suppressed, because a
  response cut off at the token limit is incomplete rather than concise.
- **Linkable views.** Item, variant, baseline toggle, and run are encoded in the
  URL fragment, so any view can be shared and browser back/forward works.
- **Markdown rendering.** Responses are parsed in the browser. Raw HTML in a
  response is escaped, and the result is sanitized, so model-authored markup is
  displayed as text and never executed. Literal placeholders such as `<token>`
  remain visible.

## Vendored libraries

Both are committed so the viewer works offline with no build step.

| Library | Version | License | File |
|---|---|---|---|
| [marked](https://github.com/markedjs/marked) | 18.4.1 | MIT | `vendor/marked.umd.js` |
| [DOMPurify](https://github.com/cure53/DOMPurify) | 3.5.1 | Apache-2.0 / MPL-2.0 | `vendor/purify.min.js` |

Each file retains its upstream license header. Updating is a deliberate act:
replace the file, update this table, and re-run the verification steps.
