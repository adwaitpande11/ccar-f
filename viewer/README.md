# Results viewer

A single-page reader for eval results. Compare two responses side by side, step
through items, switch variants, and read the rendered model response with its
scores.

![Viewer](docs/images/viewer.png)

## Run it

The viewer fetches its data, and browsers block `fetch` from `file://`. Serve
the repo root over HTTP:

```bash
python -m http.server 8000
```

Then open <http://localhost:8000/viewer/index.html>.

## Comparing two responses

The viewer opens in **two-pane mode**: the left pane on baseline, the right pane
on the first non-baseline variant. That is the comparison the eval is about —
what a compressed variant kept, and what it lost.

Each pane has its own item, variant, and run. Nothing is shared, so the panes
can show different items when you need to.

### Focus

Click a pane to focus it. The focused pane is outlined and marked `focused`.

The **Previous** and **Next** buttons inside a pane move that pane only. The
common workflow is: leave the left pane on baseline, focus the right pane, and
shuffle the right pane through variants.

Focus defaults to the right pane on load, so the first click of Next does what
you expect.

### Single-pane mode

The **Compare two** button in the toolbar toggles between two panes and one.
Collapsing keeps the pane you were focused on.

### Runs

When the selected variant has more than one run for that item, the pane shows a
run selector. It defaults to the run whose retention is closest to the mean, and
the score header always shows that run's own scores — never an average.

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

- **Truncated responses** are marked and their scores are suppressed, because a
  response cut off at the token limit is incomplete rather than concise.
- **Linkable views.** Both panes are encoded in the URL fragment, so any
  comparison can be shared and browser back/forward works.
- **Responsive layout.** Panes sit side by side above 1100px and stack below it.
  The layout is pure CSS, so resizing never loses a pane's selection.
- **Markdown rendering.** Responses are parsed in the browser. Raw HTML in a
  response is escaped, and the result is sanitized, so model-authored markup is
  displayed as text and never executed. Literal placeholders such as `<token>`
  remain visible.

## URL fragment

Each visible pane is one `pane=` entry, so the number of entries also encodes
the mode:

```
#pane=0:item=explain-vector-db,variant=baseline,run=1&pane=1:item=howto-venv,variant=bluf
```

One entry means single-pane mode; two means comparison.

### Legacy links

Links written before comparison existed use the flat form:

```
#item=howto-venv&variant=telegraphic&baseline=1&run=1
```

These still open, restored into a single pane. `baseline=1` is translated to
`variant=baseline`, because baseline is now an ordinary variant rather than a
separate toggle. Writing always emits the per-pane form.

## Vendored libraries

Both are committed so the viewer works offline with no build step.

| Library | Version | License | File |
|---|---|---|---|
| [marked](https://github.com/markedjs/marked) | 18.4.1 | MIT | `vendor/marked.umd.js` |
| [DOMPurify](https://github.com/cure53/DOMPurify) | 3.5.1 | Apache-2.0 / MPL-2.0 | `vendor/purify.min.js` |

Each file retains its upstream license header. Updating is a deliberate act:
replace the file, update this table, and re-run the verification steps.
