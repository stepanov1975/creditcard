# Digital merchant fields from positioned glyphs

**COMPLETE, 2026-12-12.** The [supplemental comparison](#supplemental-comparison)
reached **312/317 (98.42%)** after the user confirmed the 18 ambiguous source
readings. The original frozen result remains **298/317 (94.01%)**.
The target here is complete merchant text on
all billed starts, the stricter of the two rates in the
[preceding evaluation](merchant-midpoint-fresh.md).

```text
Scope answer: YES — improve complete merchant extraction from digital statement rows
Experiment: row-profiles
Extraction hypothesis: Recovering printed field boundaries, glyph spacing and merchant lines before detail achieves at least 95% complete merchant text over all billed starts.
Measurement: paired exact/N, exact/P, missed and extra outputs, changes to text versus alignment, uncertain readings, financial stability
Fixed inputs: baseline d4474478e3249870e3410867d4dca5e4ce94a52c, synthetic tests, six training documents for development, ten different training documents for evaluation, every page
Smallest allowed files: experiments/row_extraction/merchant_glyphs.py and one focused helper if needed, tests/experiments/row_extraction/test_merchant_glyphs.py, this report and live status, ignored artifacts/merchant-glyph-profile-v1/**
Required output: runnable deterministic extractor and verified paired results with any genuine source ambiguities isolated
Stop condition: 95% on frozen fresh data, real review/data dependency or invalid experiment. No production integration, protected access, tuning on scored data or reference changes after scoring.
```

## Plan and boundaries

1. Before private access, commit this plan. Reuse training metadata and exclude
   every prior merchant selection identity, including byte copies. Rank remaining
   digital-only identities by SHA-256 of UTF-8 `merchant-glyph-profile-v1`, NUL
   and identity, breaking ties by identity. Reserve the first six exclusively
   for development and the next ten exclusively for evaluation. No substitutions.
   Verify file hashes before use. Keep evaluation PDFs sealed until candidate
   freeze. Include empty pages and keep repeated cases.
2. Inspect development layouts only. Develop on invented positioned evidence
   through the experimental merchant extraction function, testing failures first.
   Reuse the parser's billed transaction discovery. Preserve identity, financial
   fields and original evidence. Address separate indicator bands, same-field
   codes, primary glyph geometry, continuation versus separate explanation,
   literal punctuation and directional reading order. Commit the tested candidate
   before evaluation. Save method outputs privately without reference inputs.
3. Reuse the preceding visual and native source protocol on the ten evaluation
   documents. Census all billed starts from page images, verify date positions,
   inspect merchant crops and native character inventories, preserve native
   punctuation and complete continuations. Mark genuine uncertainties before
   scoring. Freeze source readings independently of predictions. No fabricated
   human labels. Future sections are separate.
4. Use the preceding primary band from eight points above the printed baseline
   through two points below. Require positive horizontal overlap, at least half
   output height vertically, unique greatest intersection over union and no
   collisions. Match each output by its own primary evidence. Also compare both
   texts at common transaction locations to isolate geometry effects. Treat
   missing outputs, abstentions and unresolved readings as zero in exact/N.
   Require NFC and collapsed Unicode whitespace only. Use Decimal rates and
   compare the unrounded count to 95%. Report by document and overall, including
   all changed outcomes and any unassigned emissions. Verify independently.
5. The target is provisional digital training-sample accuracy, not OCR,
   human-verified ownership or private corpus acceptance. If short, isolate
   remaining causes. Do not rerun a tuned method on the same data, resample to
   reach the target, or silently relax exactness. Continue independent work if
   review is needed.

## Candidate freeze

Definition `d1f1e93` preceded input access. Twelve prior selections excluded
30 identities, leaving 48 digital-only training documents. The fixed ranking
assigned six to development and ten to evaluation. The remaining 32 were
not selected. Development covered 54 billed transactions, all with usable
glyphs. This is coverage only.

The [experimental profile](../../experiments/row_extraction/merchant_glyphs.py)
accepts the existing statement result and returns replacements by transaction
ID. With no supported replacement the candidate keeps the original text and
box. The parser result is immutable, so both methods use the same discovery,
billed starts and financial interpretation. The experiment changes neither
public JSON nor CSV output.

- For a description followed by a date, require positioned digital evidence,
  a unique primary line aligned to the date header end and a second aligned
  header edge. Use the preceding and description heading ends as boundaries
  on this right-aligned profile. Do not cut a continuous token.
- Group glyphs by printed baseline, preserve embedded identifiers and printed
  punctuation, and use the primary field glyph union for location. Only inspect
  continuation rows already attached by the parser. Stop at a gap, a field
  exit or a wider explanation lacking merchant alignment.
- The [synthetic checks](../../tests/experiments/row_extraction/test_merchant_glyphs.py)
  cover cross-column recovery, indicator exclusion, hyphens, codes, repeated
  text, continuation/detail boundaries and rejection controls. The proposal
  is a deterministic experiment. Complex bidi runs, ambiguous headers, OCR
  and alternative alignments remain limitations.

## Frozen result

Candidate `a4a6b1700d4d2b5980a243f04fdb83891375775d` preceded evaluation
access. All ten selected digital training statements ran with the archived
baseline parser and a fresh cache. The profile read those results without
source references. I inspected all 26 pages and the merchant crops before
opening predictions. Eighteen pages contained billed starts, two contained
only future starts among transaction tables and six had neither. Two of the
billed pages also included future starts. All 21 future starts stayed outside
the denominator. Printed date positions and a second PDF character trace
confirmed the census and the field character inventories.

The source protocol used visually located columns and lines, the preceding
0.8 point gap rule for word spacing, native punctuation and separate checks
of right-to-left order. I froze the readings and marked 18 unresolved before
scoring. Eight have a wrapped, unpaired parenthesis. Ten mix Hebrew and
Latin runs. All 317 billed starts remain in the denominator, including
these 18 and the one missed row. There were no absent fields.

| Document | Billed | Clear | Baseline exact | Baseline text at profile locations | Profile exact | Text edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 8 | 8 | 0 | 0 | 8 | 8 |
| 2 | 23 | 20 | 12 | 15 | 20 | 7 |
| 3 | 52 | 50 | 37 | 42 | 50 | 10 |
| 4 | 64 | 62 | 46 | 50 | 62 | 14 |
| 5 | 16 | 16 | 0 | 0 | 16 | 16 |
| 6 | 81 | 78 | 61 | 61 | 77 | 18 |
| 7 | 9 | 9 | 0 | 0 | 9 | 9 |
| 8 | 6 | 6 | 0 | 0 | 6 | 6 |
| 9 | 12 | 10 | 8 | 8 | 10 | 4 |
| 10 | 46 | 40 | 33 | 35 | 40 | 8 |
| **Total** | **317** | **299** | **197** | **211** | **298** | **100** |

Exact/N rose from **62.15% to 94.01%** (+31.86 percentage points).
Exact/P rose from **65.89% to 99.67%**. The frozen 95% hypothesis fell
short even though all but one clear field matched. The threshold requires
302 exact fields. The 18 unresolved readings alone cap this comparison at
299. Human-verified accuracy and ownership are **NOT MEASURED**.

## Accounting for the gains

Both methods used the same 316 transactions. Baseline evidence matched 300
starts with 17 misses and 16 unassigned outputs. The profile matched 316
with one miss and zero unassigned outputs. Every match was nonempty. Neither
method had ties or collisions. The 16 recovered locations all failed the
half-height rule with the baseline boxes. Fourteen already had correct text
and two also required text corrections.

Of **101 gains and zero losses**, 14 came from locating the primary line
alone. At the same locations, **87 gains and zero losses** came from text.
The remaining 13 of 100 text changes affected unresolved readings.

| Correction at common locations | Exact gains |
| --- | ---: |
| Removed an adjacent indicator and recovered a missing second line | 22 |
| Removed an adjacent indicator with the second line already present | 17 |
| Restored printed hyphen spacing | 21 |
| Preserved native quote characters | 18 |
| Recovered truncated text | 7 |
| Recovered truncated text and fixed spacing | 2 |

The one clear miss came from a separate, earlier-billed table above the
main table. No discovered region overlapped it. Both versions omitted the
row. Reconciliation of the ten statements therefore does not establish
complete coverage. The profile returned one text and box per transaction
and left the serialized parser result byte-identical, including all dates,
financial fields, groups and reconciliation.

## Verification and review plan

An independent Decimal overlap calculation reproduced the assignments, exact
decisions, changes and per-document counts. Replaying the committed profile
reproduced every replacement. I checked the source hashes, the separate
indicator positions, the reading pins and the saved outputs. The references
and extractor share PDF evidence, so errors may be correlated. This sample
includes repeats and provides no estimate for scans or unseen populations.
No protected access, accepted reference changes, private corpus VERIFY,
production integration or merge occurred.

All 3,850 repository tests, eight local evaluation tests, Ruff format and
lint checks and mypy passed. The ignored local directory
`artifacts/merchant-glyph-profile-v1/` holds
the evidence and `review.pdf`. Before scoring I grouped 18 unresolved
occurrences into seven source readings for separate user review. The sheet
shows numbered pieces from the source drafts and the repeated crops.
The user can confirm the reading order or give corrections by letter.
Record any supplied transcriptions separately and compare them with the
saved predictions using the same matches, normalization and denominator.
Unresolved groups retain zero credit. Keep the frozen result unchanged.
No tuning or resampling.

## Supplemental comparison

The user confirmed all seven proposed source readings, covering 18 occurrences.
I recorded that confirmation separately in the ignored experiment directory.
I checked the saved file hashes, verified that every unresolved occurrence
appeared exactly once in the review and compared both methods against the
same confirmed text. The remaining 299 readings still rely on AI and PDF
evidence. This review covered source text only. It did not adjudicate which
transaction owned each output.

| Source evidence | Starts | Baseline exact | Baseline text at profile locations | Profile exact |
| --- | ---: | ---: | ---: | ---: |
| AI and positioned PDF text | 299 | 197 | 211 | 298 |
| User-confirmed readings | 18 | 4 | 4 | 14 |
| **Total** | **317** | **201** | **215** | **312** |

The supplemental result exceeds the 302 matches needed for 95%. Complete
merchant text improved from **63.41% to 98.42%** on the same ten digital
training documents. The 111 gains comprise 97 text corrections and 14
location corrections alone, with zero losses. Resolving uncertainty added
14 matches to the profile and four to the baseline without changing any
prediction. The frozen score above remains the original experiment result.

Three outputs omitted a second line, one reversed a dotted sequence of
letters and one transaction was in the undetected table. Independent
verification reproduced all 317 decisions and per-document counts from
the saved statements and profile outputs using the original Decimal
geometry check. No candidate, sample, scoring rule or accepted gold changed.

The 95% objective is complete for this sample. No further review is needed
for this comparison. A future experiment could test short continuation lines
on synthetic layouts. Keep the scored documents frozen. Production integration
and private corpus verification remain outside this result.
