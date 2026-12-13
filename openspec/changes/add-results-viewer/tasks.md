# Tasks

## 1. Generate the metadata sidecar

- [x] 1.1 Add a command that emits `results/meta.json` from
  `evals/data/items.yaml` and `evals/prompts/variants.yaml`, mapping item ids to
  prompts and categories, and variant ids to labels. Verify the output contains
  an entry for every item and variant in the YAML.
- [x] 1.2 Add a test asserting the sidecar covers every item and variant in the
  YAML sources and that its shape matches the documented contract. Verify with
  `python -m pytest -q`.
- [x] 1.3 Document the sidecar contract in `viewer/README.md`, including that it
  is optional and what the viewer does without it. Verify the documented shape
  matches the generated file.

## 2. Vendor the rendering libraries

- [x] 2.1 Add `marked` v18.4.1 UMD build and DOMPurify v3.5.1 to a `viewer/vendor/`
  directory, preserving each file's license header. Verify both files are
  present, non-empty, and start with their upstream license comment.
- [x] 2.2 Record the pinned versions and licenses in `viewer/README.md`. Verify
  the documented versions match the vendored file headers.

## 3. Build the viewer

- [x] 3.1 Create `viewer/index.html` with the layout: item header, variant
  selector, score header, response pane, and previous/next controls. Verify it
  loads in a browser with no console errors.
- [x] 3.2 Implement results loading with schema validation, showing a named
  error for malformed input. Verify by loading a deliberately broken JSON file
  and confirming the error names the problem.
- [x] 3.3 Derive items, variants, and runs from the loaded file with no
  hardcoded counts or identifiers. Verify by loading a results file with extra
  items and an unfamiliar variant and confirming both render.
- [x] 3.4 Implement metadata resolution with fallback to raw identifiers. Verify
  by loading with the sidecar present, absent, and missing one entry.
- [x] 3.5 Implement item navigation with boundary handling and a position
  indicator. Verify first/last item disable the correct control.
- [x] 3.6 Implement variant selection that persists across item changes. Verify
  by selecting a variant, moving to the next item, and confirming the same
  variant is shown.
- [x] 3.7 Implement Markdown rendering with HTML escaping before parsing and
  sanitization after. Verify `<token>` and `<ID>` render as literal text, a
  fenced code block renders with its language, a table renders as a table, and
  nested lists preserve nesting.
- [x] 3.8 Implement the score header showing density, retention, and
  readability, with a truncated marker that suppresses comparability. Verify
  against a known row from `results/raw.jsonl`.
- [x] 3.9 Implement the baseline toggle and, when baseline has multiple runs, a
  run selector defaulting to the run closest to the mean. Verify the selected
  run's own scores are shown, not an aggregate, and that the selector is absent
  when a variant has one run.
- [x] 3.10 Encode item, variant, baseline, and run in the URL fragment and
  restore state on load. Verify a copied URL reopens the same view and that
  browser back/forward works.

## 4. Verify against the real data

- [x] 4.1 Render every committed response and confirm none is visibly truncated
  or mangled by the renderer. Verify by stepping through every item and variant
  and checking the constructs inventory from `design.md` renders.
- [x] 4.2 Confirm no model-authored markup executes: load a response containing
  a script tag or event-handler attribute and verify it displays as text.
- [x] 4.3 Confirm the viewer works against a results file with a different
  `model` value and a different item count, proving reusability. Verify by
  editing a copy of the JSON and loading it.

## 5. Publish and document

- [x] 5.1 Add `viewer/README.md` usage instructions covering the HTTP-serving
  requirement and the reusable-file workflow. Verify the documented command
  serves the viewer successfully.
- [x] 5.2 Add a screenshot and a link to the top-level `README.md`. Verify the
  image renders and the link resolves.
- [x] 5.3 Configure GitHub Pages to serve the viewer and verify the published
  URL loads the committed results.

## Workflow follow-up

- Archive the change after the viewer is published and verified.
