# Plan figures and tables together

Use one short plan in the paper's existing figure notes. Link each row to its
Figure Contract or table source. Keep data definitions in the linked source
and colors in the shared palette. This approach draws on
[PaperDraw's planning workflow](https://github.com/xzx34/PaperDraw/blob/main/roles/planner.md).

## Read the paper through its figures

Start with the sentence you want a reader to remember. Name the problem,
what the method changes and the observation that supports the claim. Then
hide the body text and read the main figures and tables in PDF order.
Include their captions. Write down the conclusion this shorter route
actually supports. Compare it with the abstract before editing the artwork.

| If the short reading leaves a question | Change the first place that can answer it |
| --- | --- |
| Why does the baseline fail? | Show the same input under both methods. Keep the scale, order and labels fixed. Mark the first step where the outputs diverge. |
| What did the authors contribute? | In the overview, trace one example through the new operation. Move the list of libraries and implementation options to the methods section. |
| How large is the gain? | Place the matched baseline beside the result. Name the unit and population in the caption. Keep historical baselines identifiable. |
| When does the conclusion fail? | Put a failure case or limiting condition beside the result it qualifies. Keep the qualifier when shortening the abstract. |

For a key result, give the caption, first mention and conclusion different
jobs. The caption states what changed and under which conditions. The first
mention directs attention to the comparison that explains it. The conclusion
tells readers what decision the evidence supports and what remains open.

### Worked example with two denominators

Suppose a paper says a new review policy “improves repairs.” The following
illustrative counts come from two separate sets of attempts. An independent
check scores every accepted patch.

| Feedback | Attempts | Accepted | Incorrect among accepted | Correct and accepted per attempt |
| --- | ---: | ---: | ---: | ---: |
| A | 20 | 16 | 4/16 | 12/20 |
| B | 20 | 10 | 1/10 | 9/20 |

A plot of the fourth column alone invites a broader conclusion than the
data support. Try two aligned bars, each covering 20 attempts. Divide A into
12 correct acceptances, 4 incorrect acceptances and 4 rejections. Divide B
into 9, 1 and 10. Label the conditional fractions separately.

- **Caption.** Among accepted patches, the error rate fell from 4/16 to
  1/10. Correct acceptances fell from 12 to 9 per 20 attempts.
- **First mention.** Read the rejected segment alongside the errors. Policy
  B accepted six fewer patches overall.
- **Conclusion.** A team choosing a policy must weigh fewer incorrect
  acceptances against fewer usable repairs. To learn which individual patches
  the policy would reject, apply both policies to the same candidates.

### Inspect the compiled page

At normal reading size compare the smallest meaningful label with the
caption next to it. If the label is hard to read, try giving the main
comparison a full row or moving a secondary panel to the appendix. Check
that the first reference and its evidence are easy to find together. After
reflow, inspect both neighboring pages for split examples, detached caveats
and stranded headings. Preserve the venue template and the project's
[typography and export rules](academic-aesthetics.md).

This reading exercise draws on Zhuang Liu's
[Writing Guide](https://github.com/zlab-princeton-internal/writing-guide/blob/bcdf2aa627551475868064df11443c7564502ce4/README.md)
and [Figure & Table Guide](https://github.com/zlab-princeton-internal/figure-guide/blob/26efd48245f8265dc2e8fe7f25e5e66acdbf0ffd/README.md).
The example uses invented data.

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
