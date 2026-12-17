# Plan figures and tables together

Use one short plan in the paper's existing figure notes. Link each row to its
Figure Contract or table source. Keep data definitions in the linked source
and colors in the shared palette. This approach draws on
[PaperDraw's planning workflow](https://github.com/xzx34/PaperDraw/blob/main/roles/planner.md).

## Give each figure or table a job

Read the research questions, captions, nearby text and appendix. List each
figure and table by its stable LaTeX label. Preserve choices the author has
already made. For each proposed change, identify the first passage that needs
the evidence and the width available there.

| Reader's question | What the reader should learn | Evidence and placement |
| --- | --- | --- |
| How often did each method succeed? | Both have the same success rate. | Exact counts in the results table beside the baseline comparison. |
| Did they succeed on the same cases? | Each solves a case the other misses. | Paired outcomes in a matrix beside the discussion of disagreement. |

Keep panels together when they support one conclusion. Move an unrelated
panel to its own discussion. If a plot only repeats the table, keep the
clearer of the two. Put extended breakdowns in the appendix.

## Check what the records support

Record the input files, fields, filters, split, unit of observation, measurement
units and denominator in the contract or table notes. Distinguish measurements
from estimates. For paired results, check key uniqueness and compare the sets of
case IDs before joining. Resolve missing or duplicate keys before claiming
full coverage. Check that disjoint groups sum to the stated population and
label subsets explicitly.

In the illustrative example above, each method succeeds on three of five
cases. If their successful IDs are {1, 2, 3} and {2, 3, 4}, two cases pass
both, one passes only the first, one passes only the second and one passes
neither. Without the IDs or an equivalent joint count, the table alone
cannot justify the second claim.

## Choose and verify the layout

For a consequential design choice, compare two sketches at the intended
width. A case grid preserves individual identities. A matrix emphasizes
counts. Keep the evidence fixed. Record the preferred reading order and which
choice the author approved. Label an unreviewed choice as a recommendation.
Use [the existing preview tool](../scripts/review_figure.py) for equal-width
PNG comparisons.

1. **Evidence review.** Independently recompute the plotted values from the
   inputs. Reconcile row and column totals, ties, subsets and uncertainty with
   the tables, caption and prose. Ask a second reader to check the interpretation
   when one is available. Keep private data within the authorized workspace.
2. **Visual review.** Inspect the actual export at print size and in grayscale.
   Check reading order, legends and clipping against the Figure Contract.
3. **LaTeX review.** Install the selected asset, caption and references.
   Run the project's build from the source directory and inspect each changed
   page, including nearby floats. Save the working directory, figure and
   paper rebuild commands, inspected pages and unresolved issues in the plan.
