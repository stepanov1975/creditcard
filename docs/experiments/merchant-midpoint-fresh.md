# Fresh merchant boundary evaluation

**Complete, 2026-12-12.** The user asked to proceed with the
[visual screening follow-up](merchant-visual-screen.md). This paired training
pilot uses provisional AI readings and positioned PDF text. It requires no
new human labels and makes no human ownership claim.

```text
Scope answer: YES — measure complete merchant-field extraction after the header midpoint correction
Experiment: row-profiles
Extraction hypothesis: The correction increases complete merchant text matches without losing an exact match, reducing coverage or changing monetary identity.
Measurement: paired provisional exact matches, gains, losses, omissions, unmatched emissions, ambiguous readings, changes to financial fields and reconciliation
Fixed inputs: fc2b4072513bcb95dc6ab2e62d6f264c4eae0268 versus its parent 201cc0fbb5df7656d99ea14ff61efe0e9b6e8fe0, six new digital training documents, every page
Smallest allowed files: this report, live status and ignored artifacts/merchant-midpoint-fresh-v1/**
Required output: paired change, source audit of disagreements and explicit unresolved cases
Stop condition: verified measurement, insufficient eligible documents, invalid experiment or unavailable inputs. No tuning, protected access, accepted reference changes or merge.
```

## Frozen plan

1. Reuse training split and source mode metadata. Exclude every identity in
   earlier `artifacts/merchant-*/selection.json` files and require digital-only
   evidence. Order by SHA-256 of UTF-8 `merchant-midpoint-fresh-v1`, NUL and
   document identity, then by identity. Take six distinct identities, verify
   bytes and lock selection before rendering. Include **every page**, even
   empty ones, to increase the chance of observing a boundary change without
   choosing pages by parser behavior. No replacements.
2. Run ordinary `parse_statement` separately from each archived source tree
   with disjoint initially empty caches and no reference input. Keep outputs
   sealed until source readings are frozen. Capture failures as outcomes,
   distinguishing operational failures from normal parser statuses.
3. Inspect source images, census billed transaction starts and locate the
   full merchant column and owned continuations. Exclude future sections,
   adjacent columns and separate explanations. Use positioned native text
   inside the visual regions to check characters, punctuation and reading
   order independently of the parser. Read Hebrew right to left, preserving
   LTR runs, printed spacing, codes and continuation order. Use native
   punctuation for visually indistinguishable characters. Leave conflicting
   or unclear readings unresolved. Freeze the source census, regions, readings
   and uncertainties before comparing outputs. No reference edits after scoring.
4. Reuse the previous [geometry matcher](merchant-ownership-fresh-evaluation.md)
   per document and page. Require positive horizontal overlap, at least half
   the primary output row height vertically, unique greatest intersection
   over union and no duplicate assignments. Never match on text. Keep missing
   outputs in the denominator. Report billed starts N, clear present P,
   absences A and unresolved U. Compare one nonempty output to each clear
   reading using NFC and collapsed Unicode whitespace. Report exact/P and
   exact/N, coverage, omissions, ties, collisions, unassigned emissions,
   absence errors and paired changes by document. Use Decimal for rates.
5. Inspect changed fields against pixels and positioned text. Check all
   transactions for financial, date, grouping and reconciliation changes.
   Record residual error types. A gain requires a positive exact delta,
   no losses, no coverage decrease, no additional absence or unassigned
   errors, stable financial results and no unresolved comparisons. A zero
   delta on an evaluable sample shows no measured gain. Distinguish unresolved
   effects, and make no estimate if the denominator is zero. Independently
   reproduce matching and scores. No OCR, population or human-verified claims.

## Result

**Three additional exact fields and zero losses among 132 clear readings.**
The strict hypothesis is **inconclusive** because five of nine changed fields
had unresolved source readings. Human-verified accuracy is **NOT MEASURED**.

| Document | Billed | Clear | Matched rows | Earlier exact | Candidate exact | Changed outputs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 24 | 22 | 23 | 17 | 18 | 3 |
| 2 | 9 | 9 | 8 | 6 | 6 | 0 |
| 3 | 18 | 18 | 18 | 0 | 0 | 0 |
| 4 | 8 | 8 | 7 | 4 | 4 | 0 |
| 5 | 17 | 15 | 17 | 10 | 10 | 2 |
| 6 | 62 | 60 | 56 | 40 | 42 | 4 |
| **Total** | **138** | **132** | **129** | **77** | **80** | **9** |

Exact/P increased from **58.33% to 60.61%** (+2.27 percentage points using
unrounded rates). Exact/N increased from **55.80% to 57.97%**. The latter
counts only clear exact matches over all billed starts, including uncertain
and unmatched cases in the denominator. Neither parser emitted transactions
from the future section. All six documents reconciled in both runs. Comparing
the complete results after removing only merchant and description values
found no differences in any other field, including transaction evidence,
amounts, dates, groups, diagnostics and reconciliation.

## Source checks and limits

Definition `7d34ac9` preceded input access. Eleven earlier selections excluded
24 distinct documents from 78 in training. All 54 remaining documents were
digital-only. The six selected file hashes matched. The 14 pages included ten
with billed starts, one with five future starts and three with neither.
Both versions ran on all six documents with separate empty caches.

I inspected the page layouts, then the table images and complete merchant
crops. I used column edges and line positions to select native glyphs. Within
lines, positive word gaps were separated from touching glyphs at 0.8 PDF
points. Hebrew order retained embedded LTR runs. The draft readings were
visually checked against the source before scoring. A separate PDF text trace
confirmed every non-space character inventory and the printed date column
confirmed start positions. Native punctuation resolved lookalike glyphs.
No predictions were shown during this work.

**N = 138, P = 132, A = 0, U = 6.** Five repeated wrapped fields contained
an unpaired parenthesis with unclear logical ordering. One field mixed
Latin, Hebrew and digits with uncertain order. These six were marked
ambiguous before opening predictions. No absence errors were possible.
The references are provisional. Shared PDF evidence can produce correlated
errors, and six training documents do not establish population accuracy.

## Changed fields and residual errors

Visual review of all nine changes found restored left-edge text inside the
merchant column. Of the four clear cases, three became exact. The fourth
retained a straight-quote versus Hebrew gershayim discrepancy. The five
ambiguous wrapped fields recovered primary-line text but still omitted or
reformatted the second line. No ambiguous case contributed a gain or loss.

The candidate's 52 remaining failures on clear readings break down as follows.

| Exclusive category | Count | Evidence |
| --- | ---: | --- |
| Outside-field indicator | 18 | All on one foreign-purchase table spanning two pages. Positioned text confirmed a separate narrow indicator. Thirteen also lost the entire second line. |
| Hyphen spacing alone | 13 | Exact after removing only extra spaces around hyphens. |
| Geometry rejection | 9 | Output row height exceeded twice the reference start band height, precluding the required half-height overlap. |
| Missing field text | 7 | Six shortened primary fields and one lost continuation. |
| Punctuation | 5 | Four quote-only differences and one quote plus hyphen-spacing difference. |

Both versions emitted 138 transactions. Each matched 129 uniquely, all
with nonempty merchants. There were nine unmatched references and nine
unassigned emissions per version, zero ties or collisions, and no empty
outputs on matched rows. Nine tall unassigned boxes explain the matching
limitation. Do not infer nine missing transactions. The original rule and
denominators stand. No post-score reference, parser or matcher changes were
made.

## Verification and next action

Independent Decimal overlap and text checks reproduced the matches, per-document
scores and paired counts. Selection, source, reading, parser and output pins
verified. Eight local synthetic checks, 3,835 repository tests, Ruff and mypy
passed. Local assets and the optional six-case source sheet are under ignored
`artifacts/merchant-midpoint-fresh-v1/`. This measurement is complete without
human review. Historical confirmations remain unchanged. No private corpus
VERIFY, production integration, held-out access, gold or baseline change occurred.

Next, use invented layouts to test a separate indicator between the merchant
and date columns, including complete second lines before conversion details.
Include negative controls with short codes inside the merchant field. Keep
these six scored documents frozen.
