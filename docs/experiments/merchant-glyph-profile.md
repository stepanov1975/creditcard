# Digital merchant fields from positioned glyphs

**In progress, 2026-12-12.** The user requested continued work to 95% detection
or a genuine need for human review. The target here is complete merchant text on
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
