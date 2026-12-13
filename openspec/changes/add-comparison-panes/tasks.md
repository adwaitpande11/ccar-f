# Tasks

## 1. Restructure state around panes

- [x] 1.1 Replace the global `state.itemIndex`, `state.variantId`,
  `state.showBaseline`, and `state.baselineRun` with a `state.panes` array of
  `{ itemIndex, variantId, run }` plus `state.focusedPane` and
  `state.paneCount`. Verify the viewer still loads and shows the first item with
  no console errors.
- [x] 1.2 Change every render function to take a pane argument instead of
  reading globals. Verify single-pane rendering is unchanged by comparing the
  rendered text and scores for three items against the pre-change behaviour.
- [x] 1.3 Add a test or scripted check that no render function reads pane state
  from a global. Verify by grepping for `state.itemIndex` and `state.variantId`
  and confirming no matches remain outside the pane objects.

## 2. Make baseline a variant

- [x] 2.1 Remove the `showBaseline` toggle and its checkbox, and treat
  `baseline` as a normal entry in the variant selector. Verify selecting
  baseline shows the baseline response and its scores.
- [x] 2.2 Make the run selector per-pane, shown whenever the selected variant
  has more than one run for that pane's item. Verify it appears for baseline and
  is absent for single-run variants.
- [x] 2.3 Translate the legacy `baseline=1` URL parameter to
  `variant=baseline` on read. Verify a pre-change URL opens the same response it
  did before.

## 3. Add the second pane and focus

- [x] 3.1 Add a second pane container and render both panes from
  `state.panes`. Verify both panes show a response and their own scores.
- [x] 3.2 Implement focus: clicking a pane focuses it, the focused pane is
  visibly indicated, and the global previous/next controls act only on it.
  Verify by focusing the right pane, pressing next, and confirming the left pane
  did not move.
- [x] 3.3 Default focus to the right pane on load in two-pane mode. Verify the
  right pane is focused without clicking.
- [x] 3.4 Give each pane its own variant selector and run selector, and confirm
  changing one pane leaves the other unchanged. Verify by changing the right
  pane's variant and checking the left pane's variant and run are untouched.
- [x] 3.5 Render only the pane that changed. Verify by changing the right pane's
  variant and confirming the left pane's DOM was not re-parsed, using a
  temporary counter or a DOM identity check.

## 4. Add single-pane mode and responsive layout

- [x] 4.1 Add an explicit single/dual mode control, defaulting to dual. Verify
  single-pane mode shows one pane and behaves as the viewer did before this
  change.
- [x] 4.2 Lay the panes out with CSS grid: side by side above the breakpoint,
  stacked below. Verify by resizing across the breakpoint and confirming both
  panes remain readable and neither pane's selection is lost.
- [x] 4.3 Confirm the layout is driven by CSS only, with no JavaScript resize
  handler. Verify by resizing with JavaScript paused and confirming the layout
  still changes.

## 5. Encode both panes in the URL

- [x] 5.1 Write per-pane state to the fragment in the documented form. Verify
  the fragment contains one entry per visible pane.
- [x] 5.2 Read per-pane state, falling back to legacy keys, then to defaults.
  Verify all three paths: a per-pane URL, a legacy URL, and no fragment.
- [x] 5.3 Verify a copied URL restores both panes to different items, variants,
  and runs, and that back/forward restores both panes at each history entry.

## 6. Verify against the real data

- [x] 6.1 Step through every item with the left pane on baseline and the right
  pane on each variant, confirming both responses render and both score headers
  match `results/raw.jsonl`. Verify no combination shows a mismatched score.
- [x] 6.2 Confirm the escaping and sanitization behaviour still holds in both
  panes: `<token>` and `<ID>` render literally, and a script tag or event
  handler displays as text. Verify with a hostile fixture in each pane.
- [x] 6.3 Confirm the viewer still works against a results file with a different
  model and a different item count. Verify by loading an edited copy.

## 7. Document

- [x] 7.1 Update `viewer/README.md` with the two-pane workflow, the focus model,
  the single/dual mode control, and the new fragment format including legacy
  compatibility. Verify the documented fragment example opens the described
  view.
- [x] 7.2 Update the screenshot in `docs/images/viewer.png` to show two panes
  comparing baseline against a compressed variant. Verify the image renders in
  the top-level README.

## Workflow follow-up

- Archive the change after the comparison view is verified in a browser.
