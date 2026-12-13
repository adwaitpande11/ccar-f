# Proposal

## Why

The viewer shows one response at a time. Comparing a compressed variant against
baseline means toggling back and forth and holding the previous answer in your
head — which is exactly the wrong way to judge whether compression lost
information. The eval's central claim is a *difference*, and the reader cannot
show a difference.

## What Changes

- Add a second response pane, so two responses are visible at once.
- Each pane has its own source selection: variant and run. Item is controlled by
  that pane's own previous/next controls.
- Add a focus concept. Clicking a pane focuses it; the global previous/next
  controls move only the focused pane. This lets the left pane stay on baseline
  while the right pane is shuffled through variants.
- Panes are independent: the left and right pane may show different items, so
  two items can be compared when needed.
- Lay out side by side on wide screens and stacked on narrow ones.
- Encode both panes in the URL fragment so a comparison is linkable.
- Keep the existing single-pane behaviour available, so a reader who wants one
  response at a time is not forced into a split view.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `results-viewer`: the reader gains a second pane, per-pane source selection,
  pane focus, and a responsive two-pane layout. The existing requirements for
  loading, navigation, variant selection, rendering, escaping, scores, and
  baseline comparison are extended to apply per pane rather than globally.

## Impact

- `viewer/index.html`: state becomes per-pane; render, URL sync, and event
  handling are restructured around a pane model.
- No changes to the eval harness, scoring, the results schema, or the metadata
  sidecar.
- No new dependencies. The vendored Markdown parser and sanitizer are reused.
- Existing single-pane URLs must keep working, so the fragment format is
  extended rather than replaced.
