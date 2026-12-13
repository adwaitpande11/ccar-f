# Proposal

## Why

Three problems make the comparison view less useful than it should be:

1. **The panes can show different items.** Comparing item 1's answer against
   item 2's answer is meaningless — the eval compares *variants on the same
   item*. Allowing independent items invites a comparison that has no
   interpretation.
2. **The reader cannot see the instruction that produced each response.** The
   variant label says "Telegraphic (Sanskrit-style)", but the actual system
   prompt is what explains the difference in output. Without it the reader has
   to trust the label.
3. **The response text does not start at the same vertical position in both
   panes.** The readability reason wraps to a different number of lines, so the
   two responses begin at different heights and cannot be read line by line.

## What Changes

- Both panes share one item. Moving to the next or previous item moves both
  panes together.
- Remove pane focus. It existed only to route previous/next to one pane; with a
  shared item that job no longer exists.
- Show each pane's system prompt, resolved from the metadata sidecar. Baseline
  has an empty system prompt and is labelled as the model default rather than
  shown as a blank box.
- Align the top of the response text across panes, so both responses begin at
  the same vertical position regardless of how much the header above them
  varies.
- Extend the metadata sidecar to carry each variant's system prompt.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `results-viewer`: item navigation becomes shared across panes; pane focus is
  removed; the metadata contract gains the system prompt; the viewer displays
  the system prompt per pane; and the panes align their response text.

## Impact

- `viewer/index.html`: pane state loses `itemIndex`; focus handling is removed;
  a system-prompt block is added; the pane grid gains row alignment.
- `evals/meta.py`: emits `system` per variant.
- `evals/tests/test_meta.py`: the variant shape assertion changes.
- `results/meta.json`: regenerated.
- No changes to the results schema, scoring, or the runner.
- Existing URLs that encode different items per pane must still open, with the
  left pane's item winning.
