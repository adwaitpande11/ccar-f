# Spec Delta

## ADDED Requirements

### Requirement: Show the system prompt per pane

The viewer SHALL display, for each pane, the system prompt that produced the
response being shown.

#### Scenario: Variant with a system prompt

- **WHEN** a pane shows a variant whose system prompt is non-empty
- **THEN** that pane displays the system prompt text

#### Scenario: Baseline has no system prompt

- **WHEN** a pane shows the baseline variant, whose system prompt is empty
- **THEN** that pane states that no system prompt was used and the response is
  the model default, rather than showing an empty block

#### Scenario: System prompt unavailable

- **WHEN** the metadata file is absent or lacks a system prompt for the variant
- **THEN** the pane indicates the system prompt is unavailable and continues to
  show the response

#### Scenario: System prompt changes with the variant

- **WHEN** the reader selects a different variant in a pane
- **THEN** that pane displays the newly selected variant's system prompt

### Requirement: Align response text across panes

When two panes are displayed side by side, the viewer SHALL position the start
of the response text at the same vertical offset in both panes, regardless of
how much the content above it varies in height.

#### Scenario: Headers of different heights

- **WHEN** the two panes have header content of different heights, such as a
  readability reason that wraps to more lines in one pane
- **THEN** the response text in both panes begins at the same vertical position

#### Scenario: Stacked layout

- **WHEN** the panes are stacked because the viewport is narrow
- **THEN** each pane's response follows its own header, and no alignment is
  applied across panes

#### Scenario: Alignment survives content changes

- **WHEN** the reader changes a pane's variant and the header height changes
- **THEN** the response text remains aligned across panes

## MODIFIED Requirements

### Requirement: Resolve prompts and labels from metadata

The viewer SHALL resolve item prompts, variant labels, and variant system
prompts from an optional metadata file, and SHALL fall back to displaying raw
identifiers when that file is absent or lacks an entry.

#### Scenario: Metadata available

- **WHEN** the metadata file is present and contains the current item and variant
- **THEN** the viewer shows the item's prompt text, the variant's label, and the
  variant's system prompt

#### Scenario: Metadata absent

- **WHEN** the metadata file is missing
- **THEN** the viewer still presents the reader and shows raw identifiers in
  place of prompts and labels

#### Scenario: Metadata missing one entry

- **WHEN** the metadata file lacks an entry for the current item or variant
- **THEN** the viewer shows the raw identifier for that entry and continues

### Requirement: Navigate items

The viewer SHALL let the reader move to the previous and next item, and SHALL
show the current position within the item set. Both panes SHALL show the same
item.

#### Scenario: Move to the next item

- **WHEN** the reader activates next
- **THEN** both panes show the next item's prompt and their own selected
  variants for that item

#### Scenario: Boundary of the item set

- **WHEN** the reader is on the first or last item
- **THEN** the control that would move past the boundary is unavailable

#### Scenario: Position indicator

- **WHEN** any item is displayed
- **THEN** the viewer shows which item is current and how many items exist

#### Scenario: Panes stay on the same item

- **WHEN** the reader moves to another item
- **THEN** both panes show that item, never different items

### Requirement: Select a variant

The viewer SHALL let the reader choose which variant's response to read in each
pane, and SHALL show the selected variant's label in that pane.

#### Scenario: Switch variant

- **WHEN** the reader selects a different variant in a pane
- **THEN** that pane shows that variant's response for the current item

#### Scenario: Variant selection persists across items

- **WHEN** the reader selects a variant in a pane and then moves to another item
- **THEN** that pane shows the same variant for the new item when that variant
  exists for it

### Requirement: Encode both panes in the URL

The viewer SHALL encode the shared item and each pane's variant and run in the
URL fragment, and SHALL restore both panes from it.

#### Scenario: Share a comparison

- **WHEN** the reader copies the URL while two panes show different variants
- **THEN** opening that URL restores the item and both panes' selections

#### Scenario: Existing single-pane URL

- **WHEN** a URL written before two panes existed is opened
- **THEN** the viewer restores it as a single-pane view with the same selection

#### Scenario: URL encoding different items per pane

- **WHEN** a URL encodes a different item for each pane
- **THEN** the viewer opens on the left pane's item and shows both panes on it

#### Scenario: Back and forward

- **WHEN** the reader navigates back or forward after changing a pane
- **THEN** the item and both panes are restored to the state at that history
  entry

## REMOVED Requirements

### Requirement: Focus a pane

**Reason**: Focus existed only to route the previous/next controls to one pane.
Both panes now share one item, so there is nothing to route and the concept no
longer earns its place.

**Migration**: No reader action is required. The previous/next controls move
both panes together, and each pane's variant selector remains directly
clickable.

### Requirement: Compare different items across panes

**Reason**: Comparing one item's answer against another item's answer has no
interpretation. The eval compares variants on the same item, so allowing
independent items invited a meaningless comparison.

**Migration**: No reader action is required. Both panes follow the shared item.
A URL that encoded different items per pane opens on the left pane's item.
