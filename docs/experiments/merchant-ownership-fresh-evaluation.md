# Fresh integrated merchant-field evaluation

Status: IN_PROGRESS. Authorized by the user's 2026-09-21 request to continue
merchant recognition improvement. This is the single active objective.

```text
Scope answer: YES — measure complete merchant-field ownership after the integrated boundary and continuation fixes
Experiment: row-profiles
Extraction hypothesis: The integrated parser increases correctly owned exact merchant fields over the pre-boundary-fix parser, without losing previously exact transactions
Measurement: paired complete-field exact matches, coverage, omissions and ownership errors
Fixed inputs: candidate 3c3941f2f3ca0554e3a9a5d120c1b36f85f7e558; comparator f6e3e0a72b4ede7ae15d7651af35d8d39fe6bb88; six further digital-only training documents selected below
Smallest allowed files: this report and live status; artifacts/merchant-ownership-fresh-v1/**
Required output: paired source-reviewed evaluation, or quantified preparation and editable source-only review packet awaiting the declared human reviewer
Stop condition: completed measurement, invalid experiment or real input dependency; no post-score tuning, protected evaluation access, gold/baseline changes or merge
```

## Frozen method

1. Before accessing new evaluation inputs, commit this definition and freeze both
   source trees. Use ordinary `parse_statement` with the same installed dependencies
   and separate initially empty OCR caches. Source hashes and output hashes remain
   private. No production behavior changes belong to this evaluation.
2. Reuse training membership/source-mode metadata from the existing training
   bundle. Exclude every identity in all prior `artifacts/merchant-*/selection.json`
   files, including byte-identical copies. Unknown modes are ineligible. Previous
   selection consumed the last eligible OCR-backed document; this objective makes
   **digital-only** claims. If that inventory assumption is wrong, retain the
   digital-only design and report it; do not change quotas after inspection.
3. Rank eligible digital-only identities by SHA-256 of UTF-8
   `merchant-ownership-fresh-v1`, NUL, identity; break ties by identity. Take six.
   Rank physical pages by SHA-256 of UTF-8 `merchant-ownership-fresh-page-v1`, NUL,
   identity, NUL, one-based page number; break ties by page number. Take one page
   per document. Verify source identities and freeze selection before rendering.
   No replacement for empty/difficult pages. Stop on insufficient membership or
   unverifiable exclusions/source identities.
4. Review selected page images independently of predictions. Same-document pages
   supply context only. Census every transaction start on the selected page;
   distinguish billed, future and uncertain scope. Draft the complete printed
   merchant field and owned continuation regions, preserving codes and location
   text. Native text may assist only after visual inspection. Unclear fields
   remain unresolved. The user is the declared human reviewer: AI drafts never
   become human confirmations automatically.
5. Reuse the editable source-only worksheet with a new packet identity, page images,
   CSV/JSON suggestions and all confirmations false. The user corrects omissions,
   readings and ownership regions and confirms all six page censuses. Freeze
   returned references before inspecting paired differences or scoring. Generate
   both parsers' predictions independently; normal unsupported/unreconciled results
   count as outcomes, while operational failures are dependencies.
6. Apply the same matching and metric definitions as the
   [previous fresh evaluation](row-extraction-continuation-fresh-sample-report.md#metrics-and-decision):
   positive horizontal overlap, vertical overlap at least half the output-row
   height, unique greatest IoU; reject ties and duplicate assignments, never match
   on text. Billed starts define N = P + A + U. Keep omissions in the denominator.
   Exact text uses NFC and collapsed Unicode whitespace, preserving punctuation,
   case and order. Report text equality separately from verified ownership E/P
   and E/N, coverage, ties/collisions, unassigned emissions, absence errors and
   unresolved outcomes. Use Decimal rates; zero denominator is NOT MEASURED.
7. After source-reference freezing, prepare method-hidden output ownership review
   for the same human reviewer. Full transaction boxes are context, not merchant
   atom claims. Require confirmed output ownership for verified accuracy. Support
   the hypothesis only with positive verified delta, zero previously exact losses,
   no coverage decrease or added ownership/absence errors, complete censuses and
   no unresolved fields/scope/ownership. A complete eligible zero delta falsifies
   gain on this pilot; regressions falsify no-regression. Missing review or no
   eligible billed starts means INCONCLUSIVE. Report document-level counts; make
   no population estimate or OCR claim.

This sample is disjoint from previous merchant selections within training, not
untouched held-out data. Prior non-merchant exposure and unknown near-duplicates
remain limitations. Earlier frozen evaluations and their human-review dependencies
remain unchanged. No parser tuning follows scoring on these pages.

## Plan and dependencies

- Freeze candidate/comparator, select inputs, render and author source drafts.
- Complete independent predictions and verify source-only packet, hashes,
  confirmations, CSV/JSON agreement and worksheet behavior; run repository gates.
- Await the user's source-reference confirmations, then score text and prepare
  output ownership review; finish verified measurement when that review arrives.

Accuracy: **NOT MEASURED**. Next action: commit this definition, then execute
selection and preparation under the frozen rules above.
