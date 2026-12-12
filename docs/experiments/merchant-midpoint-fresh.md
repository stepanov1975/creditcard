# Fresh merchant boundary evaluation

**In progress, 2026-12-12.** The user asked to proceed with the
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
