# Merchant boundary recovery and image review

**Status** Complete, 2026-12-12. The user asked to make progress using image
understanding without another round of human review.

```text
Scope answer: YES — test a merchant boundary correction and measure whether source images can screen complete-field errors
Experiment: row-profiles
Extraction hypothesis: A close merchant fragment separated from its neighbor can survive an inferred header midpoint without absorbing outside text. Visual screening can clear at least half of frozen fields without clearing any wrong text.
Measurement: synthetic exact text and atom ownership with rejection controls, plus visual clears, false clears, flagged errors and reviews deferred against frozen human readings
Fixed inputs: invented positioned cells for development only. For screening, all 89 document-disjoint, 16 continuation and 42 integrated training cases with human-confirmed text, using each pilot's saved candidate output.
Smallest allowed files: normalization_description.py and its existing test module, this report and live status, ignored artifacts/merchant-visual-screen-v1/**
Required output: tested deterministic correction and empirical review workload/error counts
Stop condition: both measurements complete, unavailable inputs or invalid experiment. No production integration, protected access, gold changes or post-score tuning.
```

## Plan frozen before input access

1. Use the existing public `extract_description` test seam with synthetic rows.
   Test the interaction between recovering a close edge cluster from a multi-cluster
   neighboring cell and excluding clusters in a separate UNKNOWN column. Only an
   inferred header midpoint can yield to stronger same-line adjacency evidence.
   Preserve hard boundaries, unrelated indicators, distant fragments and
   ancillary claims. Require a positive synthetic gain with no control losses.
   Finish development before viewing cases. Never apply the change to the old
   scored samples or use them for tuning.
2. Independently screen the saved unchanged-order, continuation and integrated
   outputs, respectively, once per reference. Use merchant-area pixels from the
   reviewed source regions and the corresponding saved text, withholding per-case
   reference strings, prior judgments, notes and scores. Aggregate reports are
   already known. This tests checking text given a located field, **not** finding
   transactions, confirming evidence ownership or reading an entire statement.
   Keep omissions. Do not add the earlier parser as a second vote.
3. Clear only if the visible complete text agrees, including codes, continuations,
   punctuation, case, order and word separation. Flag definite errors including
   missing outputs. Defer ambiguity, including uncertain spacing or reading
   order. Both flags and deferrals require follow-up. Freeze all decisions
   privately before comparing with the human strings using NFC plus collapsed
   Unicode whitespace. Require at least 74 clears of 147 with zero false clears.
   Report by pilot and evidence mode, including errors caught and missed, and
   repeat the score independently. No second attempt after scoring.

The existing pilots are AI-assisted, single-human-confirmed training references.
They have different parsers and samples. Pooling measures this review exercise
only. Keep all previous ownership reviews pending and all confirmation flags
unchanged. Private inputs and judgments stay local.

## Boundary correction

Definition committed at `201cc0f`. The two rules in
[description extraction](../../src/ccparser/normalization_description.py)
could undo each other. Header projection can place a merchant word in a
neighboring cell. Proximity recovered the word, then the separate-column
filter removed it again solely because it lay beyond the estimated midpoint.

The correction resolves the conflict on primary rows. It requires multiple
clusters in the neighboring cell, an inferred header boundary without separator
support, and a different cluster under the neighboring header. The edge cluster
must lie outside that header, overlap the merchant vertically by at least half
the smaller height, and be closer to the merchant than to any other cluster in
its cell. The gap must be nonnegative and at most 0.6 times the smaller height.
The rest of the neighboring cell stays ancillary. No token spelling is used.

The [synthetic tests](../../tests/test_normalization_description.py) exercise
both left and right neighbors. Against the archived source at definition time,
**0/2** close fragments survived. The candidate preserves **2/2** with correct
atom ownership. Both versions pass **13/13 controls** covering separators,
header overlap, distance, inside/outside indicators and existing recovery.
A separate invented two-transaction page reproduced the loss through discovery
and normalization. The candidate restores the complete field, preserves the
other merchant and reconciles. The old parser also reconciled.

The synthetic hypothesis is supported. This demonstrates a mechanism that can
cause truncation. Whether it caused the earlier observed losses remains unknown.
No prior evaluation page was run through the candidate.

## Visual screen of saved outputs

All 18 distinct source copies matched the training selections, and all three
human answer files matched the frozen digests. I checked the 147 saved
outputs against their source regions in shuffled order, using enlarged merchant
crops and word separators in the rendered output. I recorded one judgment per
case before scoring. The assistant saw the historical aggregate findings.
The source regions themselves carry information from the previous review.

| Frozen output | Fields | Text errors | Cleared | Wrong clears | Flagged | Wrong flags | Deferred |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Document-disjoint, digital | 73 | 34 | 37 | 0 | 35 | 1 | 1 |
| Document-disjoint, OCR | 16 | 6 | 8 | 0 | 6 | 0 | 2 |
| Continuation, digital | 16 | 16 | 0 | 0 | 16 | 0 | 0 |
| Integrated, digital | 42 | 12 | 30 | 1 | 11 | 0 | 1 |
| **Total** | **147** | **68** | **75** | **1** | **68** | **1** | **4** |

The screen flagged **67 of 68 errors** and would have left **72 of 147 fields**
for follow-up. Of the 75 cleared fields, 74 matched exactly. The missed error
was a straight double quote versus Hebrew gershayim. They look similar but
remain distinct under NFC. The incorrect flag involved mixed Hebrew and Latin
reading order. All four deferrals were text-exact.

**The zero-false-clear hypothesis failed.** This supports prioritizing review
by image disagreement. It does not establish safe automatic acceptance, time
saved, or performance on unlocated fields or new documents. A visual read alone
cannot reliably distinguish every Unicode representation. No threshold or
decision changed after scoring.

## Verification and next action

Independent CSV checks reproduced all 147 displayed outputs, exactness flags
and aggregate counts from the JSON comparison. The local sheets, order,
decisions, counts and checks are in ignored
`artifacts/merchant-visual-screen-v1/`. The 397 focused tests and all 3,835
repository tests passed with process tracing available. Ruff formatting, lint
and mypy passed. No new private corpus VERIFY was run. No protected split,
accepted gold, baseline, historical prediction or human confirmation changed.
The candidate remains unmerged. Fresh accuracy and human-verified ownership
are **NOT MEASURED**.

Next, measure the frozen boundary correction on a separate, predeclared digital
training sample. Use image review for disagreement analysis and check
punctuation and logical order against independent positioned source text.
Keep such findings provisional and separate from human ownership scores.
