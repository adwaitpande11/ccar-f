# results-viewer Specification

## Purpose

A browser-based reader that presents eval results as navigable, rendered model
responses so a reader can verify the eval's claims by reading the evidence.

## Requirements

### Requirement: Load a results file

The viewer SHALL load a results file whose records carry `item_id`, `category`,
`variant_id`, `run`, `density`, `retention`, `readability`, `output_tokens`, and
`text`. The viewer SHALL accept any file with this schema, not only the one
committed to this repository.

#### Scenario: Load the committed results

- **WHEN** the viewer is opened and the committed results file is available
- **THEN** the viewer presents the first item with its variants selectable

#### Scenario: Load a different results file

- **WHEN** the viewer is given a results file produced by a different model
- **THEN** the viewer presents that file's items and variants without code changes

#### Scenario: Malformed results file

- **WHEN** the results file is missing required fields or is not valid JSON
- **THEN** the viewer shows an error message naming the problem and does not
  render a partial reader

### Requirement: Derive structure from the loaded file

The viewer SHALL derive its item set, variant set, and run set from the loaded
results file. It SHALL NOT assume a fixed number of items, variants, or runs, a
fixed set of variant identifiers, or a particular model.

#### Scenario: Results file with more items

- **WHEN** the loaded file contains more items than the committed file
- **THEN** the viewer presents all of them and the position indicator reflects
  the larger total

#### Scenario: Results file with an unfamiliar variant

- **WHEN** the loaded file contains a variant identifier the viewer has not seen
- **THEN** the viewer presents it alongside the others without error

#### Scenario: Results file with a single run per variant

- **WHEN** no variant in the loaded file has more than one run
- **THEN** the viewer shows no run selector

### Requirement: Resolve prompts and labels from metadata

The viewer SHALL resolve item prompts and variant labels from an optional
metadata file, and SHALL fall back to displaying raw identifiers when that file
is absent or lacks an entry.

#### Scenario: Metadata available

- **WHEN** the metadata file is present and contains the current item and variant
- **THEN** the viewer shows the item's prompt text and the variant's label

#### Scenario: Metadata absent

- **WHEN** the metadata file is missing
- **THEN** the viewer still presents the reader and shows raw identifiers in
  place of prompts and labels

#### Scenario: Metadata missing one entry

- **WHEN** the metadata file lacks an entry for the current item or variant
- **THEN** the viewer shows the raw identifier for that entry and continues

### Requirement: Navigate items

The viewer SHALL let the reader move to the previous and next item, and SHALL
show the current position within the item set.

#### Scenario: Move to the next item

- **WHEN** the reader activates next
- **THEN** the viewer shows the next item's prompt and its variants

#### Scenario: Boundary of the item set

- **WHEN** the reader is on the first or last item
- **THEN** the control that would move past the boundary is unavailable

#### Scenario: Position indicator

- **WHEN** any item is displayed
- **THEN** the viewer shows which item is current and how many items exist

### Requirement: Select a variant

The viewer SHALL let the reader choose which variant's response to read for the
current item, and SHALL show the selected variant's label.

#### Scenario: Switch variant

- **WHEN** the reader selects a different variant
- **THEN** the viewer shows that variant's response for the current item

#### Scenario: Variant selection persists across items

- **WHEN** the reader selects a variant and then moves to another item
- **THEN** the viewer shows the same variant for the new item when that variant
  exists for it

### Requirement: Render responses as Markdown

The viewer SHALL render each response from Markdown to HTML so that headings,
bullet and numbered lists, nested lists, tables, bold and italic spans, inline
code, and fenced code blocks display as formatted content.

#### Scenario: Response containing a code block

- **WHEN** a response contains a fenced code block
- **THEN** the viewer displays it as a preformatted block with its language
  preserved

#### Scenario: Response containing a table

- **WHEN** a response contains a Markdown table
- **THEN** the viewer displays it as an HTML table

#### Scenario: Response containing nested lists

- **WHEN** a response contains a list nested inside another list
- **THEN** the viewer preserves the nesting

### Requirement: Escape literal HTML in responses

The viewer SHALL treat HTML-like text in a response as literal text, so that
content such as `<token>` or `<ID>` is displayed rather than interpreted as a tag
or dropped.

#### Scenario: Angle-bracket placeholder

- **WHEN** a response contains `<token>` inside inline code
- **THEN** the viewer displays the text `<token>` and does not remove it

#### Scenario: Embedded markup is not executed

- **WHEN** a response contains a script tag or an event-handler attribute
- **THEN** the viewer displays it as text and does not execute it

### Requirement: Show per-response scores

The viewer SHALL display the selected response's density, retention, and
readability above the response text.

#### Scenario: Scores for a compressed variant

- **WHEN** the reader selects a variant other than baseline
- **THEN** the viewer shows that variant's density, retention, and readability

#### Scenario: Truncated response

- **WHEN** the selected response was truncated at the token limit
- **THEN** the viewer marks it as truncated and does not present its scores as
  comparable

### Requirement: Compare against baseline

The viewer SHALL let the reader view the baseline response for the current item
alongside or in place of the selected variant's response.

#### Scenario: Toggle to baseline

- **WHEN** the reader activates the baseline toggle
- **THEN** the viewer shows the baseline response for the current item

#### Scenario: Baseline has multiple runs

- **WHEN** the baseline has more than one run for the current item
- **THEN** the viewer lets the reader choose which run to read and shows that
  run's own scores rather than an aggregate

#### Scenario: Return to the selected variant

- **WHEN** the reader deactivates the baseline toggle
- **THEN** the viewer shows the previously selected variant again
