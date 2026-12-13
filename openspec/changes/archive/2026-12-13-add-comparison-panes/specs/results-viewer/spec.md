# Spec Delta

## ADDED Requirements

### Requirement: Show two response panes

The viewer SHALL be able to display two response panes at once, each showing one
response with its own scores.

#### Scenario: Two panes visible

- **WHEN** the viewer is in two-pane mode
- **THEN** both panes are visible, each showing a response and its scores

#### Scenario: Single-pane mode remains available

- **WHEN** the reader chooses single-pane mode
- **THEN** the viewer shows one pane and behaves as it did before two panes
  existed

#### Scenario: Pane identity

- **WHEN** two panes are visible
- **THEN** each pane is distinguishable as the left or right pane

### Requirement: Select a source per pane

Each pane SHALL have its own source selection covering variant and run. Changing
one pane's selection SHALL NOT change the other pane's selection.

#### Scenario: Independent variant selection

- **WHEN** the reader selects a different variant in the right pane
- **THEN** the left pane continues to show its own variant

#### Scenario: Independent run selection

- **WHEN** the reader selects a different run in one pane
- **THEN** the other pane's run selection is unchanged

#### Scenario: Run selector visibility

- **WHEN** the selected variant has more than one run for the pane's item
- **THEN** that pane shows a run selector, and the selector is absent when the
  variant has a single run

### Requirement: Focus a pane

The viewer SHALL track which pane is focused, SHALL indicate the focused pane
visibly, and SHALL direct the global previous/next controls to the focused pane
only.

#### Scenario: Focus by clicking

- **WHEN** the reader clicks a pane
- **THEN** that pane becomes the focused pane and is visibly indicated

#### Scenario: Next advances only the focused pane

- **WHEN** the reader activates next while the right pane is focused
- **THEN** the right pane moves to the next item and the left pane stays on its
  current item

#### Scenario: Focus persists across navigation

- **WHEN** the reader moves the focused pane to another item
- **THEN** the same pane remains focused

#### Scenario: Default focus

- **WHEN** the viewer loads in two-pane mode
- **THEN** a pane is focused without the reader having to click first

### Requirement: Compare different items across panes

Each pane SHALL track its own item independently, so the two panes may show
different items.

#### Scenario: Panes on different items

- **WHEN** the left pane is on one item and the right pane is moved to another
- **THEN** both panes show their own item's prompt and response

#### Scenario: Position indicator per pane

- **WHEN** two panes show different items
- **THEN** each pane shows its own position within the item set

#### Scenario: Boundary per pane

- **WHEN** a pane is on the first or last item
- **THEN** that pane's movement past the boundary is unavailable, independently
  of the other pane

### Requirement: Lay out panes responsively

The viewer SHALL place the two panes side by side when the viewport is wide
enough and stacked when it is not.

#### Scenario: Wide viewport

- **WHEN** the viewport is wide
- **THEN** the panes are displayed side by side

#### Scenario: Narrow viewport

- **WHEN** the viewport is narrow
- **THEN** the panes are stacked vertically and both remain readable

#### Scenario: Resize

- **WHEN** the viewport is resized across the breakpoint
- **THEN** the layout changes without losing either pane's selection

### Requirement: Encode both panes in the URL

The viewer SHALL encode each pane's item, variant, and run in the URL fragment,
and SHALL restore both panes from it.

#### Scenario: Share a comparison

- **WHEN** the reader copies the URL while two panes show different selections
- **THEN** opening that URL restores both panes to those selections

#### Scenario: Existing single-pane URL

- **WHEN** a URL written before two panes existed is opened
- **THEN** the viewer restores it as a single-pane view with the same selection

#### Scenario: Back and forward

- **WHEN** the reader navigates back or forward after changing a pane
- **THEN** both panes are restored to the state at that history entry

## MODIFIED Requirements

### Requirement: Navigate items

The viewer SHALL let the reader move each pane to the previous and next item,
and SHALL show each pane's current position within the item set.

#### Scenario: Move to the next item

- **WHEN** the reader activates next for a pane
- **THEN** that pane shows the next item's prompt and its variants

#### Scenario: Boundary of the item set

- **WHEN** a pane is on the first or last item
- **THEN** the control that would move that pane past the boundary is
  unavailable

#### Scenario: Position indicator

- **WHEN** any item is displayed in a pane
- **THEN** that pane shows which item is current and how many items exist

### Requirement: Select a variant

The viewer SHALL let the reader choose which variant's response to read in each
pane, and SHALL show the selected variant's label in that pane.

#### Scenario: Switch variant

- **WHEN** the reader selects a different variant in a pane
- **THEN** that pane shows that variant's response for its current item

#### Scenario: Variant selection persists across items

- **WHEN** the reader selects a variant in a pane and then moves that pane to
  another item
- **THEN** that pane shows the same variant for the new item when that variant
  exists for it

### Requirement: Show per-response scores

The viewer SHALL display each pane's density, retention, and readability above
that pane's response text.

#### Scenario: Scores for a compressed variant

- **WHEN** a pane shows a variant other than baseline
- **THEN** that pane shows the variant's density, retention, and readability

#### Scenario: Truncated response

- **WHEN** a pane's response was truncated at the token limit
- **THEN** that pane marks it as truncated and does not present its scores as
  comparable

### Requirement: Compare against baseline

The viewer SHALL let the reader view a baseline response in either pane, so a
compressed variant can be compared against the baseline it compressed.

#### Scenario: Toggle to baseline

- **WHEN** the reader selects baseline as a pane's variant
- **THEN** that pane shows the baseline response for its current item

#### Scenario: Baseline has multiple runs

- **WHEN** the baseline has more than one run for a pane's item
- **THEN** that pane lets the reader choose which run to read and shows that
  run's own scores rather than an aggregate

#### Scenario: Return to the selected variant

- **WHEN** the reader selects a non-baseline variant in a pane that was showing
  baseline
- **THEN** that pane shows the newly selected variant's response

#### Scenario: Baseline in one pane

- **WHEN** the reader selects baseline as a pane's variant
- **THEN** that pane shows the baseline response for its current item

#### Scenario: Baseline beside a variant

- **WHEN** one pane shows baseline and the other shows a compressed variant for
  the same item
- **THEN** both responses and both sets of scores are visible at once
