# Outreach package: author notifications + community issue

Supersedes Parts 3–4 of `rotation2/eprint/SUBMISSION_GUIDE.md` — updated to cover both papers (Rotation-II cost audit + Rotation-III implementation audit).

**Timing rule (from venue strategy):** author emails go out the day Rotation-II (`xxxx/114284`) posts publicly — not before. Do NOT wait for Rotation-III to post: every Rotation-III artifact referenced below is already public at the repository and Zenodo DOI `10.5281/zenodo.25238770`, so the emails are complete and accurate regardless of Rotation-III editorial state. If Rotation-III has an ePrint number by send time, fill the optional bracket; otherwise omit that clause. The lattice-estimator issue waits ~2 weeks or until any author replies. No press, ever, on this framing: no break exists, and the community punishes overclaiming permanently.

**Note on the Gmail drafts:** versions that describe Rotation-II only are missing the implementation-audit content below, which is the part these specific authors most need to see (the oracle-path clarification for Hou–Jiang; the CodedDualAttack hygiene note for Ogilvie). Use the versions in this file.

Fill in bracketed bits before sending.

---

## Email 1: Hou–Jiang team

```
Subject: Rotation geometry audits of the enhanced hybrid attack — cost model and implementation

Dear Dr. Hou, Dr. Jiang,

I'm writing because a two-part research project of mine audits the
rotation-independence assumption in your enhanced hybrid attack work
(ePrint 2026/366), and I want you to see the results before they're widely
discussed.

Short version: your numbers are fine, and your implementation is fine.

Part one (cost model): I reproduced your rows exactly in your own pinned code,
then recomputed three parameter rows end-to-end with geometry-corrected hit
probabilities, integer repetition counts, and full cost accounting. For random
implementations the corrected cost is bit-identical to your published values.
The independence assumption is mathematically false but operationally absorbed,
and I can explain why regime by regime.

Part two (implementation): I audited enhanced_hybrid_attack at commit d60cac0.
Your dropped columns are re-randomized every iteration (seed=iteration), and
your rotation scan is exhaustive — so the implementation is faithful to the
independence model in practice. One clarification I made explicit in the paper,
because a superficial reading of the code could mislead someone: the
secret-dependent column selection in drop_and_solve_correct_guess is confined
to the --correct oracle validation mode and is not an attacker capability.
I've flagged it as a test harness so nobody cites it as adaptive geometry.

Two things you may want to know regardless. First, structured dropped-column
layouts lose 5-8 bits end-to-end, growing with ring degree — independence is a
silent implementation assumption, and it may be worth stating explicitly in the
paper. Second, the estimator caps rotation amplification implicitly by the
BKZ/SVP cost ratio (in the benchmark row, ~954 of 1024 rotations), and which
rotations are counted is unspecified — a modeling decision that seemed worth
surfacing, especially since Ogilvie's estimator charges the full degree with
no cap, and neither paper documents the difference.

The preprint is Rotation-II [ePrint number once public], with the artifact
archived at DOI 10.5281/zenodo.25238476. The implementation audit is public
now at the same repository (release v3.0.1, DOI 10.5281/zenodo.25238770)
[optional, omit if unknown: and is in editorial review as xxxx/NNNNNN].
All code, data, audit registries, and reproduction logs are public and pinned.
I would welcome any comments, and I would be glad to correct anything I got
wrong.

Best,
Nikolas Sapalidis
```

## Email 2: Tab Ogilvie

```
Subject: Rotation geometry audits of mlwe-hybrids — your numbers hold, one hygiene note

Dear Dr. Ogilvie,

I'm writing because a two-part project of mine audits the rotation-independence
assumption in your mlwe-hybrids estimator and simulations, using your own code
at the exact pinned submodule commit (6019056).

Your numbers are fine, and in a slightly interesting way: your rows sit in what
I call the anti-saturated regime, where the rotation union is dominated by the
first-order term np, which is geometry-independent — so the independence
approximation is exact to within one part in 10^13, not merely close. Cost
scaling is continuous in the hit probability there, so this was the case where
any correction would have shown up. It doesn't. Your simulations use random
guessing sets, so they're faithful to the independence model in practice.

One hygiene note, offered in the spirit of measurement rather than criticism:
the CodedDualAttack verification harness splits coordinates into contiguous
FFT/lattice blocks — exactly the layout family that is dangerous under rotation
amplification (contiguous layouts lose 5-8 bits end-to-end on the rows I
measured, because overlapping rotations succeed or fail nearly together). It is
completely safe as it stands, because that attack path does not implement
rotation amplification. But if rotations are ever added there, the measured
loss applies immediately, so it may be worth a one-line comment in the code.

Also possibly of interest: your estimator charges all n rotations with no cap,
while the Hou–Jiang enhanced estimator caps rotation count implicitly by the
BKZ/SVP cost ratio. Neither paper documents the difference, so the two lineages
quietly price the same amplification for what are effectively two different
attackers. I've published a machine-readable registry mapping which estimator
rows assume independence, which cap rotations, and which ignore them.

The preprint is Rotation-II [ePrint number once public], artifact archived
at DOI 10.5281/zenodo.25238476. The implementation audit is public now at
the same repository (release v3.0.1, DOI 10.5281/zenodo.25238770)
[optional, omit if unknown: and is in editorial review as xxxx/NNNNNN].
Everything is pinned. Happy to hear any thoughts or correct anything.

Best,
Nikolas Sapalidis
```

## lattice-estimator community issue (file ~2 weeks after posting)

File at https://github.com/malb/lattice-estimator/issues

```
Title: Documentation: rotation amplification assumes independence — exact for
random implementations, not a theorem; rotation count silently capped

Body:

The primal hybrid cost model with structure leverage amplifies hit probability
over ring rotations as 1-(1-p)^bound. A two-part audit
(https://github.com/nikolas-sapa/rotation-geometry, releases v2.0.0 and v3.0.1)
establishes:

1. The independence formula is mathematically false but operationally
   exact-or-absorbed for random dropped-column implementations — published
   cost numbers are unaffected.

2. Structured (contiguous/periodic) dropped-column layouts lose 5-8 bits
   end-to-end, growing with ring degree. An audit of 23 pinned implementation
   targets found no production rotation-exploiting implementation using
   structured geometry — but two nonrotating implementations in the ecosystem
   (g6k_hybrid, CodedDualAttack) do use contiguous layouts, so the dangerous
   composition is one engineering decision away.

3. `bound` is set implicitly by the BKZ/SVP cost ratio, so the number of
   rotations charged depends on a modeling decision users cannot see, and
   which rotations are counted is unspecified.

Suggest documenting all three facts in the estimator docs. A machine-readable
registry of rotation models across estimator lineages is at
rotation3/data/estimator_archaeology_registry.json in the same repository.
Happy to prepare a documentation PR if welcome.
```

## What NOT to do (from venue strategy)

- No journalist contact. There is no break; the press-shaped version of this
  story does not exist, and pitching one burns credibility permanently.
- No framing as a break of ML-KEM, ML-DSA, or FHE parameters.
- No revision of the v1 paper.
