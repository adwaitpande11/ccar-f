# Design

## Context

See `proposal.md` - Why. Constraints that shape the approach:

- `viewer/index.html` holds `state.panes[i] = { itemIndex, variantId, run,
  renderedKey }`. `itemIndex` is per pane, which is what allows the panes to
  diverge.
- `state.focusedPane` drives a `.focused` class, a `focused` badge, and the
  routing of previous/next.
- The pane DOM is built by `buildPane()` with a fixed child order: head, prompt,
  variants, scores, reason, controls, response.
- `results/meta.json` carries `items[id] = {prompt, category}` and
  `variants[id] = {label}`. It does not carry `system`.
- `evals/prompts/variants.yaml` already holds each variant's `system` string;
  `evals/config.py` already loads it into `Variant.system`.
- Measured at a 1600px viewport, the two panes' response tops differ by 19px
  because the readability reason wraps to two lines in one pane and one in the
  other.
- CSS subgrid is supported in the target browsers; a prototype applying it
  produced 0px misalignment and still stacked correctly at 700px.

## Goals / Non-Goals

**Goals:**

- One item shared by both panes, with no way to diverge.
- The system prompt visible per pane, including an honest representation of the
  empty baseline prompt.
- Response text starting at the same vertical offset in both panes when side by
  side.
- Remove the focus concept cleanly, with no dead state left behind.

**Non-Goals:**

- Showing the user prompt inside each pane. It is shared, so it belongs in the
  header once.
- Showing token counts, model name, or other run metadata.
- Diffing the two responses.
- Changing the results schema or the runner.

## Decisions

### Decision: One `itemIndex` on the viewer, not on each pane

`state.itemIndex` moves out of the pane objects and becomes a single viewer-level
value. Panes keep only `variantId` and `run`.

This makes divergence structurally impossible rather than merely discouraged.
The alternative — keeping per-pane indices and syncing them — leaves a state
shape that can represent an invalid view.

### Decision: Delete focus rather than repurpose it

`state.focusedPane`, the `.focused` class, the `focused` badge, the
`focusPane()` function, and the `focusin`/`mousedown` handlers are all removed.

Focus had exactly one job: deciding which pane previous/next moved. With a
shared item, both panes move together, so the job is gone. Keeping the badge
would imply a distinction that no longer exists.

Consequence: the toolbar hint "Previous/Next move the focused pane" is removed
too, since it would be false.

### Decision: Emit `system` in the metadata sidecar

`evals/meta.py` adds `system` to each variant entry:

```json
{ "variants": { "bluf": { "label": "BLUF (answer first)", "system": "Lead with the answer..." } } }
```

The sidecar is the right place because the system prompt is part of the eval
definition, not of a run — the same reasoning that put `label` there.

Alternative considered: read the YAML in the browser. Rejected earlier for the
same reason as labels: it would need a third vendored library.

### Decision: Represent the empty baseline prompt explicitly

Baseline's system prompt is the empty string. Rendering an empty block would
look like a bug. The pane shows a distinct line — "No system prompt — model
default" — so the reader understands the baseline is the model's unmodified
behaviour, which is the whole point of the baseline.

This is a display decision, not a data one: the sidecar still stores `""`.

### Decision: Align response tops with CSS subgrid

The pane grid becomes a six-row grid, and each pane spans those rows with
`grid-template-rows: subgrid`. The response occupies the last row, so both
responses start at the same offset regardless of header height.

```css
.panes { display: grid; grid-template-rows: auto auto auto auto auto 1fr; }
.pane  { display: grid; grid-row: span 6; grid-template-rows: subgrid; }
```

Below the breakpoint the panes stack, and subgrid alignment is not applied
because each pane is its own row.

Alternatives considered:

- **Fixed-height header with overflow.** Rejected: truncates the readability
  reason, which is content the reader wants.
- **JavaScript measuring and padding.** Rejected: needs a resize observer and
  re-measurement on every render, and would fight the CSS layout.
- **`align-items: start` on the grid.** Rejected: aligns the pane boxes, not the
  content inside them, so the response still starts at different offsets.

### Decision: URL keeps per-pane entries but shares the item

The fragment keeps one `pane=` entry per pane, but `item` is written once at the
top level:

```
#item=explain-vector-db&pane=0:variant=baseline,run=1&pane=1:variant=telegraphic
```

Read rules:

1. If a top-level `item` is present, use it for both panes.
2. If a `pane=` entry also carries an `item`, ignore it — the top-level item
   wins. This keeps older links working without letting them diverge.
3. If only legacy flat keys are present, restore them into a single pane.

## Risks / Trade-offs

- **Subgrid support** → Supported in current Chrome, Firefox, and Safari. If it
  is unavailable the panes simply do not align; nothing breaks, because the
  fallback is the current behaviour.
- **Removing focus could surprise a reader used to it** → The badge and hint
  disappear together, so there is no stale affordance suggesting focus still
  works.
- **Older URLs encoding different items** → The left pane's item wins, which is
  the pane the reader most likely cared about. Documented in the README.
- **Long system prompts could dominate the header** → The system prompt is
  rendered in a collapsed, monospace block with a max height and its own
  scroll, so a 224-character prompt does not push the response off screen.
- **`test_meta.py` asserts the exact variant shape** → The assertion is updated
  in the same task that changes the generator, so the suite never goes red
  between commits.

## Migration Plan

1. Emit `system` in the sidecar; update the test; regenerate `meta.json`.
2. Move `itemIndex` to the viewer; remove focus.
3. Render the system prompt per pane.
4. Apply subgrid alignment.
5. Update the URL format and its read rules.
6. Verify all existing behaviour, then the three new behaviours.

Rollback: the viewer is one file and the sidecar is generated. Reverting the
commit restores the previous behaviour; no data migration is involved.

## Open Questions

None that affect the specs, approach, or task breakdown.
