# Tasks

## 1. Emit the system prompt in the metadata sidecar

- [x] 1.1 Add `system` to each variant entry in `evals/meta.py`, sourced from
  `Variant.system`. Verify `python -m evals.meta` writes a `system` key for
  every variant, and that baseline's is the empty string.
- [x] 1.2 Update `evals/tests/test_meta.py` so the variant shape assertion
  expects `{label, system}` and asserts the system value matches the YAML.
  Verify with `python -m pytest -q`.
- [x] 1.3 Regenerate `results/meta.json` and confirm every variant carries its
  system prompt and no other field changed.

## 2. Share one item across panes

- [x] 2.1 Move `itemIndex` from each pane object to a single viewer-level
  `state.itemIndex`, leaving panes with only `variantId` and `run`. Verify the
  viewer loads and both panes show the first item.
- [x] 2.2 Make previous/next move the shared item and re-render both panes.
  Verify both panes advance together and neither can be moved independently.
- [x] 2.3 Remove the per-pane previous/next buttons and place one pair of
  controls in the toolbar. Verify there is exactly one way to change the item.
- [x] 2.4 Verify no code path can set a pane's item independently: grep for
  `itemIndex` and confirm every read and write is the shared value.

## 3. Remove pane focus

- [x] 3.1 Delete `state.focusedPane`, the `.focused` class, the `focused` badge,
  `focusPane()`, and the `mousedown`/`focusin` handlers. Verify no `focused`
  string remains in the viewer and no console errors appear.
- [x] 3.2 Remove the toolbar hint about previous/next moving the focused pane,
  since it would now be false. Verify the toolbar shows no stale guidance.
- [x] 3.3 Confirm the single/dual mode toggle still works without focus: in dual
  mode both panes render, and collapsing to single pane keeps the left pane's
  selection. Verify by toggling and checking the remaining pane's variant.

## 4. Show the system prompt per pane

- [x] 4.1 Add a system-prompt block to each pane, rendered from the metadata
  sidecar. Verify a variant with a prompt shows its text and that changing the
  variant changes the text.
- [x] 4.2 Render the empty baseline prompt as an explicit statement that no
  system prompt was used and the response is the model default. Verify baseline
  shows that line rather than an empty block.
- [x] 4.3 Show an unavailable state when the sidecar is absent or lacks the
  variant's system prompt. Verify by loading with the sidecar missing.
- [x] 4.4 Constrain the system-prompt block so a long prompt does not push the
  response off screen: monospace, max height, own scroll. Verify with the
  longest prompt in the data (telegraphic, 224 characters) that the response is
  still visible without scrolling the page.

## 5. Align response text across panes

- [x] 5.1 Make the pane grid a six-row grid and have each pane span it with
  `grid-template-rows: subgrid`, so the response row starts at the same offset.
  Verify by measuring `getBoundingClientRect().top` of both response elements at
  a wide viewport and confirming the difference is 0.
- [x] 5.2 Confirm alignment holds when the readability reason wraps to a
  different number of lines in each pane. Verify with a pair where one reason is
  one line and the other is two.
- [x] 5.3 Confirm alignment is not applied when the panes are stacked. Verify at
  a narrow viewport that each response follows its own header.
- [x] 5.4 Confirm alignment survives a variant change that alters header height.
  Verify by switching a pane's variant and re-measuring.

## 6. Update the URL format

- [x] 6.1 Write the shared item once at the top level and each pane's variant
  and run in its own entry. Verify the fragment matches the documented form.
- [x] 6.2 Read the top-level item for both panes, ignoring any per-pane item.
  Verify a URL that encodes different items per pane opens on the left pane's
  item with both panes on it.
- [x] 6.3 Verify the legacy flat form still opens as a single pane, and that
  back/forward restores the item and both panes.

## 7. Verify against the real data

- [x] 7.1 Step through every item with the left pane on baseline and the right
  pane on each variant, confirming both responses render, both score headers
  match `results/raw.jsonl`, and both system prompts match the YAML. Verify no
  combination shows a mismatched score or prompt.
- [x] 7.2 Confirm escaping and sanitization still hold in both panes, including
  inside the system-prompt block: `<token>` and `<ID>` render literally and a
  script tag displays as text. Verify with a hostile fixture.
- [x] 7.3 Confirm the viewer still works against a results file with a different
  model and a different item count. Verify by loading an edited copy.

## 8. Document

- [x] 8.1 Update `viewer/README.md`: shared item, no focus, the system-prompt
  block including the baseline case, the alignment behaviour, and the new
  fragment format with its legacy and different-items rules. Verify the
  documented fragment example opens the described view.
- [x] 8.2 Update `docs/images/viewer.png` to show two panes with aligned
  responses and both system prompts visible. Verify the image renders in the
  top-level README.

## Workflow follow-up

- Archive the change after the refined view is verified in a browser.
