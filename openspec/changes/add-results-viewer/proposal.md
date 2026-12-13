# Proposal

## Why

The eval produces a results file and a Markdown summary table, but the actual
model responses are only readable by grepping a JSONL file. The most persuasive
evidence in the repo is the text itself: you can see that one variant is fluent
and short, and another is dense and hard to read. A table cannot show that.

A reader that lets someone step through item by item, switch variants, and read
the rendered response turns the eval from a claim into something verifiable.

## What Changes

- Add a single-file HTML viewer that loads a results file and presents it as a
  navigable reader.
- The viewer derives its items, variants, and runs from the file it loads. It
  assumes no fixed counts, identifiers, or model, so it works for any run of the
  eval, including runs with more items, more variants, or a different model.
- Navigation: previous/next item, and a variant selector within each item.
- Each response is rendered from Markdown to HTML in the browser, so headings,
  bullets, tables, and code blocks display as intended.
- A score header above each response shows density, retention, and readability
  for the selected variant.
- A baseline toggle shows the baseline response for the same item, so a
  compressed variant can be compared against what it compressed.
- Item prompts and variant labels are resolved from a generated metadata
  sidecar. When the sidecar is absent, the viewer falls back to raw identifiers
  and remains usable.
- Model output is escaped before Markdown parsing, so literal text such as
  `<token>` and `<ID>` renders as text rather than disappearing as unknown HTML
  tags.

## Capabilities

### New Capabilities

- `results-viewer`: a browser-based reader for eval results. Covers loading a
  results file, navigating items and variants, rendering responses, displaying
  per-response scores, and comparing against baseline.

### Modified Capabilities

None. This is the first capability in the project.

## Impact

- New files: a viewer HTML file, a metadata sidecar generator, and vendored
  Markdown and sanitizer libraries.
- No changes to the eval harness, scoring, or the `results/raw.jsonl` schema.
- No new Python dependencies; the viewer is static and needs no server.
- The viewer must be served over HTTP (or opened from a local server) because
  browsers block `fetch` of local files from `file://`. This is a documented
  usage constraint, not a code change.
- GitHub renders committed HTML as source, so the viewer needs GitHub Pages or a
  README screenshot to be visible to a visitor.
