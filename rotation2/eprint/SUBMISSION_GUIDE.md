# Submission package: what I could not do and exactly what you need to click

## Why this is a guide and not a done deed

Two hard blockers, being straight with you:

1. **ePrint submission requires your personal account login.** I cannot log in as you, and I must never handle your password or session. There is also no browser-automation tooling in this session.
2. **Author-notification emails must come from you** — an email in your name to researchers you may end up collaborating with is yours to send.

Everything short of the actual clicks is done below.

---

## Part 1: Compile the paper (2 minutes, free)

`main.tex` in this directory is a complete, self-contained paper. No local LaTeX install needed:

1. Go to https://www.overleaf.com (free account if you don't have one)
2. New Project → Upload Project → drag in `main.tex` (or: New Project → Blank, paste the file)
3. It compiles automatically. Download the PDF.

## Part 2: Submit to ePrint (10 minutes)

1. Go to https://eprint.iacr.org/submit — log in or create your account (this is the step only you can do)
2. Fill the form with this exact metadata:

**Title:**
```
Rotation Geometry in Cost Models for Hybrid Attacks on Ring/Module-LWE: An End-to-End Audit
```

**Abstract** (copy from the PDF, or plain-text version):
```
Hybrid attacks on sparse Ring/Module-LWE amplify a single decoding attempt with up to n cyclic rotations of the secret, and cost estimators price this amplification with the independent-union formula 1-(1-p)^n. Prior work showed that rotation hit events are not independent, but left open whether the error matters operationally. We answer that question end-to-end. We reproduce published estimator rows exactly in the authors' own pinned implementations, then recompute three parameter rows spanning three distinct probabilistic regimes, drawn from two independent estimator lineages, with geometry-corrected hit probabilities, integer repetition counts, and full cost accounting. In every regime, random implementations match or slightly beat the independence model: corrected end-to-end cost is bit-identical to the published baseline. We explain why: in the anti-saturated regime the union is dominated by the geometry-independent first-order term np, and in the saturated regime integer repetition thresholds absorb the deviation. However, structured dropped-column layouts inflate pair correlations by up to 10^14x and lose 5-8 bits of attack cost end-to-end, growing with ring degree. Rotation-independence in hybrid cost models is therefore a silent implementation assumption rather than a theorem. No deployed parameter set is shown to be weaker than believed.
```

**Keywords:** `lattice cryptography, hybrid attacks, Ring-LWE, Module-LWE, concrete security, cost estimation`

**Category:** `public-key cryptography` (and `cryptographic protocols` if a second is allowed)

3. Upload the PDF, confirm, done. ePrint posts within a few days (moderated).

> **Superseded:** the unified outreach package covering both papers is at `rotation3/eprint/OUTREACH_PACKAGE.md`. The drafts below are the Rotation-II-only originals, kept for the record.

## Part 3: Author notification emails

Send these the same day the ePrint posts (or slightly before, with the preprint attached). Fill in the bracketed bits.

### To the Hou–Jiang team

```
Subject: End-to-end audit of rotation amplification in the enhanced hybrid attack

Dear Dr. Hou, Dr. Jiang,

I'm writing because a research project of mine audits the rotation-independence
assumption in your enhanced hybrid attack cost model (ePrint 2026/366), and I
want you to see the results before they're public.

Short version: your numbers are fine. I reproduced your rows exactly in your own
pinned code, recomputed three parameter rows end-to-end with geometry-corrected
hit probabilities, and for random implementations the corrected cost is
bit-identical to your published values. The independence assumption is
mathematically false but operationally absorbed, and I can now explain why.

Two things you may want to know regardless. First, structured dropped-column
layouts lose 5-8 bits end-to-end, growing with ring degree — independence is a
silent implementation assumption, and it may be worth stating explicitly in the
paper. Second, the estimator caps rotation amplification implicitly by the
BKZ/SVP cost ratio (in the benchmark row, ~954 of 1024 rotations), and which
rotations are counted is unspecified — that modeling decision seemed worth
surfacing.

The preprint is at [ePrint number / GitHub release v2.0.0 URL]. All code, data,
and reproduction logs are public and pinned. I'd welcome any comments, and I'd
be glad to correct anything I got wrong about your implementation.

Best,
Nikolas Sapalidis
```

### To Thomas/Tab Ogilvie

```
Subject: Rotation geometry audit of the mlwe-hybrids cost model — your numbers hold

Dear [Dr./Mx.] Ogilvie,

I'm writing because a project of mine audits the rotation-independence
assumption in your mlwe-hybrids estimator, using your own code at the exact
pinned submodule commit (6019056).

Your numbers are fine, and in a slightly interesting way: your rows sit in what
I call the anti-saturated regime, where the rotation union is dominated by the
first-order term np, which is geometry-independent — so the independence
approximation is exact to within one part in 10^13, not merely close. Cost
scaling is continuous in the hit probability there, so this was the case where
any correction would have shown up. It doesn't.

The flip side, which may matter for implementers: structured coordinate layouts
collapse the union badly (pair correlations inflate by ~10^14x) and cost 5-8
bits end-to-end on the rows I measured. Independence is safe as a fact about
randomized implementations, not as mathematics. Full details in the preprint:
[ePrint number / GitHub release v2.0.0 URL].

Happy to hear any thoughts or correct anything.

Best,
Nikolas Sapalidis
```

## Part 4: lattice-estimator community issue (after posting, ~2 weeks later)

File at https://github.com/malb/lattice-estimator/issues — title and body:

```
Title: Documentation: rotation amplification assumes independence — safe for random implementations, not a theorem

Body: The primal hybrid attack cost model with structure leverage amplifies hit
probability over ring rotations as 1-(1-p)^bound. An end-to-end audit
(https://github.com/nikolas-sapa/rotation-geometry, release v2.0.0) shows this
is exact-or-absorbed for random dropped-column implementations but loses 5-8
bits for structured layouts, and that `bound` is set implicitly by the
BKZ/SVP cost ratio — so the number of rotations charged depends on a modeling
decision users cannot see. Suggest documenting both facts in the estimator
docs. Happy to prepare a PR against the documentation if welcome.
```

## Timing order (from venue_strategy.md)

1. ePrint submission ← you are here
2. Author emails, same day it posts
3. lattice-estimator issue, ~2 weeks later or after any author reply
4. Blog post in plain language (draft not yet written — flag for a future session)
5. Press: only if Rotation-III finds a real structured implementation
