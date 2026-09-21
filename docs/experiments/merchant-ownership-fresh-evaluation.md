# Fresh integrated merchant-field evaluation

Status: AWAITING_HUMAN_REVIEW for output ownership only; source references and
text scoring are complete. Authorized by the user's 2026-09-21 request to continue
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

- Complete: frozen sources, selection, source-only drafts and independent predictions.
- Complete: human reference confirmation, fixed text scoring, independent checks
  and anonymous output ownership review packet.
- Await the user's output ownership confirmations, then finish verified measurement
  and the predeclared hypothesis decision. No new approval is needed to resume.

## Completed preparation and source-reference handoff

Definition committed at `0bdc214` before new input access. Selection checked ten
prior merchant selection files and excluded all **18 previously selected
documents** from the 78-document training population. **60 digital-only and zero
OCR-backed documents** remained eligible. The fixed rule selected six documents
and six physical pages; all six source hashes match. No page was replaced.

Visual source review finds **42 billed transaction starts**, distributed **15 and
27** on two selected pages. The other **four pages have no starts**: notices,
rate information, advertising or summary information. One empty page begins with
a prior-page fee continuation rather than a new transaction. Context-page review
confirms that boundary and the billed/future section distinction. These are AI
census suggestions, not a human-confirmed denominator.

The source-only packet contains **42 present-field suggestions**, with six
attention notes for printed fragments, abbreviations or mixed letter/digit codes.
Two fields include owned second-line fragments. Separate category/payment/detail
columns remain outside the field. Enlarged source crops and overlays were checked;
all 42 draft character inventories agree with native text inside the marked
merchant regions. This check does not establish reading order or human accuracy.

Both frozen parsers completed all six full-document runs: **12 private outputs**
with separate initially empty OCR caches. Source trees, selection and output
hashes verify. Neither runner reads reference inputs. No paired output strings,
differences or scores were inspected. Accuracy and metric delta are **NOT
MEASURED**; the hypothesis remains **INCONCLUSIVE pending review**.

Private handoff under `artifacts/merchant-ownership-fresh-v1/`:

- `merchant-ownership-fresh-review.zip`: source-only worksheet, six PDFs,
  16 page images, draft JSON, CSV and instructions;
- `review-assets/review.html`: the same editable worksheet for local use;
- `selection.json`, `freeze.json`, `versions/` and `predictions/`: frozen inputs,
  source trees and independent outputs, kept outside the review ZIP;
- `packet-summary.json` and `verification-summary.json`: preparation checks.

The declared human reviewer is the user. Correct or confirm the 42 field readings
and their regions, add any missed starts, remove false entries and confirm all six
page censuses, including the four suggested empty pages. Every human confirmation
starts false. Return `merchant-ownership-fresh-human-field-v1-answers.json` from
the worksheet. This is the next real dependency under AGENTS.md; source readings
cannot be self-certified by the assistant. On receipt, freeze references, score
the saved outputs and prepare method-hidden ownership review under this same
objective, without a new approval request.

## Verification

Two synthetic selection checks pass. Seven worksheet checks across two JavaScript
test files cover pending confirmations, explicit page acceptance, invalid drafts,
corrections/save/load, adding omissions and rejecting earlier experiment answers.
The checks use a DOM harness; no graphical browser check was available. CSV/JSON
agree for all 42 entries; ZIP integrity and exact source-only contents pass. All
seven private Python files pass Ruff and strict mypy. Private artifacts remain
ignored; tracked changes contain only this report and live status.

Repository format/lint and mypy pass; **3,827 repository tests pass**. The initial
sandboxed run had ten external-runtime/tracing failures; the full rerun with
tracing available passed in 105.99 seconds. No production source changed. These
checks establish preparation integrity, not merchant accuracy or a new private
corpus VERIFY attestation. No protected inputs, gold, baseline or prior frozen
evaluation was changed; no production merge or remote push occurred.

## Returned references and fixed text result

The returned worksheet explicitly confirms **all 42 fields and all six page
censuses**, with no text, region, status, scope or membership changes. Original
answer bytes were frozen before scoring. All cases are billed, present and clear:
**N = P = 42; A = U = 0**. This remains an AI-assisted, single-human-reviewed
training pilot. The original draft tier label does not override explicit human
confirmations. Accepted gold and earlier evaluations remain unchanged.

| Selected-page measurement | Earlier parser | Integrated parser |
| --- | ---: | ---: |
| Unique transaction matches and nonempty outputs | 42/42 | 42/42 |
| Complete merchant text exact | 35/42 (83.33%) | 30/42 (71.43%) |
| Exact on the 15-start document | 12/15 | 10/15 |
| Exact on the 27-start document | 23/27 | 20/27 |
| Discovery/output omissions | 0 | 0 |
| Ties, collisions, multiple outputs | 0 | 0 |
| Unassigned transaction emissions | 0 | 0 |

The integrated parser has **zero gains and five previously exact losses**:
**minus five exact fields**, or **minus 11.90 percentage points**. Seven output
strings change; the other 35 are identical. All four empty selected pages remain
empty. Both parsers report the six whole documents reconciled, which does not
establish merchant-field correctness.

This is a text-level regression on the frozen sample, not an improvement. The
formal correctly-owned-exact hypothesis remains **INCONCLUSIVE pending output
ownership review**. Ownership-verified E/P and E/N are **NOT MEASURED**. No parser
was rerun, no reference was changed after scoring, and no scored page was used
for extractor tuning.

## AI source findings and ownership dependency

Source-image review of the merchant columns finds **seven new left-edge text
truncations** in the integrated outputs: five cause the exact-match losses, while
two worsen already-inexact fields. Character inventories independently confirm
that all seven changed outputs only remove characters from the earlier strings.
The lost characters are printed inside the confirmed merchant field. This
localizes the error; it does not establish a specific causal code path.

The earlier outputs have two field-text omissions, three hyphen-spacing errors
and two fragment-order/punctuation discrepancies. The integrated outputs have
nine field-text omissions, the same three spacing errors and the same two
fragment-rendering discrepancies. These categories overlap: the two integrated
fragment cases also omit field text. No wrong-transaction borrowing or words
from separate columns were observed in this AI review. The fragment cases add
an opening parenthesis and change the fragment's order, provisionally a rendering
error rather than borrowed source words. All of these ownership judgments remain
subject to human correction.

The private `evaluation/` directory contains frozen `human-answers.json` and
`reference-freeze.json`, `case-results.csv`/`.json`, `summary.json`,
`unassigned-outputs.json`, AI findings and verification summaries. The
`merchant-ownership-fresh-results-review.zip` and `ownership-review.html` provide
**49 anonymous output judgments** covering all **84 method/case pairs**. The 35
identical text/context/row cases appear once; seven transactions show two distinct
outputs in a method-hidden order. The private mapping is excluded from the ZIP.

All 49 suggestions are prefilled as correct transaction/field ownership, with
text-error notes where needed, and **all human confirmations remain false**.
Correct ownership does not mean complete or exact text. Gray boxes show complete
transaction context, including dates and amounts, not selected merchant atoms.
Locked reference regions and source images support the review.

Next dependency: `merchant-ownership-fresh-output-ownership-answers.json`, confirming
or correcting the 49 output judgments and the two transaction-bearing pages.
**Do not request reference transcription or the six source-page censuses again.**
Then finish verified scoring and the hypothesis decision under this same objective.
Further development would require separate synthetic inputs and a separate frozen
evaluation; this scored sample cannot become tuning data.

## Result verification

Six metric checks and ten ownership model/package checks pass. An independent
Decimal calculation in native page coordinates reproduces all **84 unique
matches and text comparisons**, with no unassigned emissions. Separate arithmetic
reproduces the five losses and zero gains. CSV/JSON, original reference bytes,
source-tree/output hashes, anonymous-group coverage, source images and ZIP
contents verify. All six evaluation Python files pass Ruff and strict mypy.
Worksheet scripts compile and model/package behavior is checked; no graphical
browser verification was performed.

Repository Ruff format/lint, mypy and **3,827 tests** pass (103.04 seconds).
No production code, protected inputs, accepted gold or baseline changed. No new
private-corpus acceptance, production merge or remote push is claimed.
