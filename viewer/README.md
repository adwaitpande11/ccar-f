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

### One item, two variants

Both panes always show the **same item**. Comparing one item's answer against
another item's answer has no interpretation, so the viewer does not allow it.
The item is chosen once, in the toolbar, and both panes follow it.

Each pane chooses its own **variant** and **run**. That is the only thing that
differs between them.

### System prompt

Each pane shows the system prompt that produced its response, above the scores.
This is the instruction the variant actually sent, so the difference in output
is explained rather than asserted.

Baseline has no system prompt. Rather than showing an empty box, the pane says
**"No system prompt — model default."** — which is what baseline means.

Long prompts scroll inside their own block, so they never push the response off
screen.

### Aligned responses

When the panes are side by side, the response text starts at the same vertical
position in both, even when the header above it differs in height (for example a
readability reason that wraps to two lines in one pane and one in the other).
That makes the two answers readable line by line.

The alignment is CSS subgrid. When the panes stack on a narrow screen, each
response follows its own header and no cross-pane alignment applies.

### Single-pane mode

The **Compare two** button in the toolbar toggles between two panes and one.
Collapsing keeps the left pane.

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

The item is shared, so it is written once at the top level. Each visible pane
contributes one entry carrying only its variant and run, and the number of
entries encodes the mode:

```
#item=explain-vector-db&pane=0:variant=baseline,run=1&pane=1:variant=telegraphic
```

One entry means single-pane mode; two means comparison.

### Legacy links

Two older forms still open:

```
#item=howto-venv&variant=telegraphic&baseline=1&run=1
#pane=0:item=explain-vector-db,variant=baseline&pane=1:item=code-review-bugs,variant=bluf
```

The first is the original single-pane form; `baseline=1` is translated to
`variant=baseline`. The second is the form from when panes could show different
items: the **left pane's item wins**, both panes open on it, and the URL is
rewritten to the shared form. Writing always emits the current form.

## Vendored libraries

Both are committed so the viewer works offline with no build step.

| Library | Version | License | File |
|---|---|---|---|
| [marked](https://github.com/markedjs/marked) | 18.4.1 | MIT | `vendor/marked.umd.js` |
| [DOMPurify](https://github.com/cure53/DOMPurify) | 3.5.1 | Apache-2.0 / MPL-2.0 | `vendor/purify.min.js` |

Each file retains its upstream license header. Updating is a deliberate act:
replace the file, update this table, and re-run the verification steps.
