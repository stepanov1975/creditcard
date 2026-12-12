# Merchant boundary recovery and image review

**Status** In progress, 2026-12-12. The user asked to make progress using image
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
