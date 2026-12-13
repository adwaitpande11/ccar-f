# Design

## Context

See `proposal.md` - Why. Constraints that shape the approach:

- `viewer/index.html` is a single file with one global `state` object holding
  `itemIndex`, `variantId`, `showBaseline`, and `baselineRun`. Every render
  function reads that global.
- The URL fragment currently encodes one selection: `item`, `variant`,
  `baseline`, `run`.
- Baseline is currently a *toggle* (`showBaseline`) rather than a variant in the
  selector, so "baseline" and "variant" are two different code paths.
- Runs exist only for baseline in the current data, but the viewer must not
  assume that.
- The viewer has no build step and no framework. State changes are followed by a
  full re-render of the affected DOM.
- Existing single-pane URLs are in the wild (the README documents the fragment
  format), so they must keep working.

## Goals / Non-Goals

**Goals:**

- Two panes, each with independent item, variant, and run.
- A focus model that makes "shuffle the right pane while the left stays on
  baseline" the natural default interaction.
- Responsive layout with no mode toggle beyond single/dual.
- Backward-compatible URL handling.

**Non-Goals:**

- More than two panes.
- Synchronised scrolling between panes.
- Diffing response text or highlighting added/removed claims.
- Comparing across different results files in one view.

## Decisions

### Decision: Replace the global state object with a pane array

State becomes:

```js
state = {
  rows, meta, items, variants,
  panes: [ { itemIndex, variantId, run }, ... ],
  focusedPane: 0,
  paneCount: 2
}
```

Every render function takes a pane instead of reading globals. This is the
change that makes the rest possible; without it, two panes would mean
duplicating every function.

Alternative considered: keep globals and add a `paneIndex` parameter threaded
through. Rejected: it produces the same restructuring but with hidden coupling,
and the functions would still be able to read the wrong pane's state.

### Decision: Baseline becomes a variant, not a toggle

The current `showBaseline` boolean is removed. `baseline` is already a variant id
in the results file, so selecting it is just a variant selection. This collapses
two code paths into one and makes "left pane on baseline" a normal selection
rather than a special mode.

Consequence: the existing `baseline=1` URL parameter is translated to
`variant=baseline` on read, so old links still work.

### Decision: Focus is explicit and defaults to the right pane

Clicking a pane focuses it. The global previous/next controls act on the focused
pane only. On load in two-pane mode, the right pane is focused, because the
described workflow is "left stays on baseline, right shuffles".

Focus is shown with a visible border and an accessible marker, not colour alone.

Alternative considered: per-pane arrow buttons instead of a global control.
Rejected: it doubles the controls and makes the common case (shuffle one pane)
require aiming at the correct pane's arrows.

### Decision: URL fragment uses per-pane keys

```
#pane=0:item=explain-vector-db,variant=baseline,run=1&pane=1:item=howto-venv,variant=bluf
```

Read rules, in order:

1. If any `pane=` key is present, parse per-pane state.
2. Otherwise, if legacy `item`/`variant`/`baseline`/`run` keys are present,
   restore them into the left pane and use single-pane mode.
3. Otherwise, default to two panes with the right pane focused.

Writing always emits the per-pane form. Legacy links are read-only compatibility.

Alternative considered: JSON in the fragment. Rejected: unreadable, and harder to
hand-edit when debugging.

### Decision: Responsive layout via CSS grid, not a mode toggle

A single grid with `grid-template-columns: 1fr 1fr` above a breakpoint and
`1fr` below. No JavaScript involved in layout, so resizing cannot lose state.

Single-pane mode is a separate, explicit choice (`paneCount: 1`) and is not
implied by viewport width — a narrow screen still shows both panes stacked,
because the reader asked to compare.

### Decision: Render only the panes that changed

Each pane renders into its own container. Changing the right pane's variant
re-renders only the right pane. This keeps the interaction responsive and avoids
re-parsing the left pane's Markdown on every click.

## Risks / Trade-offs

- **Restructuring touches every render function** → The existing behaviour is
  covered by manual browser verification; the task list re-verifies all of it
  after the restructure rather than assuming it survived.
- **Two panes double the Markdown parsing per interaction** → Mitigated by
  rendering only the changed pane.
- **Legacy URL translation can be subtly wrong** → Explicit test: open a
  pre-change URL and confirm the same response appears.
- **Focus can be invisible to keyboard users** → Focus is indicated with a
  border and an `aria` marker, and panes are reachable by keyboard.
- **Narrow screens make side-by-side unreadable** → Stacked layout below the
  breakpoint; both panes remain full width.
- **Removing `showBaseline` could break the baseline run selector** → The run
  selector becomes per-pane and appears whenever the selected variant has more
  than one run, which is a superset of the old behaviour.

## Migration Plan

1. Restructure state to a pane array; keep single-pane behaviour identical.
2. Convert baseline from toggle to variant selection; translate legacy URLs.
3. Add the second pane and focus model.
4. Add responsive layout.
5. Verify all existing behaviour still holds, then verify comparison behaviour.

Rollback: the viewer is a single file. Reverting the commit restores the
previous behaviour; no data or schema changes are involved.

## Open Questions

None that affect the specs, approach, or task breakdown.
