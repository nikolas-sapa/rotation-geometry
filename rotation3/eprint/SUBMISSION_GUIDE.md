# Rotation-III ePrint submission package

Same constraint as Rotation-II: ePrint submission requires your personal account login. Everything short of the clicks is done.

## Part 1: The PDF is already compiled

`main.pdf` (8 pages) is built and verified in this directory. If you ever need to rebuild: `tectonic main.tex` (or drop `main.tex` into Overleaf).

## Part 2: Submit to ePrint (10 minutes)

Go to https://eprint.iacr.org/submit and fill the form with this exact metadata.

**Title:**
```
Rotation Geometry in Implementations of Hybrid Attacks on Ring/Module-LWE: An Implementation Reality Audit
```

**Abstract (plain text):**
```
Cost estimators for rotation-amplified hybrid attacks on sparse Ring/Module-LWE price the amplified hit probability with the independent-union formula 1-(1-p)^n. Prior work established that this formula is mathematically false but operationally exact-or-absorbed for random dropped-column implementations, while structured (contiguous/periodic) layouts lose 5-8 bits of attack cost end-to-end. That result left one decisive question open: does any real hybrid-attack implementation actually use structured coordinate geometry? We answer it by auditing 23 pinned upstream targets spanning the attack, simulation, estimator, and parameter-selection ecosystem: the Hou-Jiang rotation-exploiting GPU attack, the Pulles GPU primal hybrid lineage, Ogilvie's mlwe-hybrids simulations, the g6k hybrid artifact, the coded dual attack verification harness, four estimator lineages, and the parameter-selection tooling of OpenFHE, HElib, Lattigo, and SEAL. Every coordinate-selection and rotation-ordering logic found is classified as random, pseudorandom, structured, or adaptive, with file, line, and commit evidence. The verdict is negative in the strong sense: no audited production rotation-exploiting implementation uses structured or adaptive dropped-coordinate geometry. The only rotation-exploiting attack implementation in the wild chooses fresh random columns per iteration and scans all rotations exhaustively; its secret-dependent column selection exists solely inside an oracle validation harness that no real attacker can instantiate. Two genuinely structured layouts do exist in the ecosystem, a contiguous guessed suffix in the g6k hybrid and a contiguous FFT/lattice split in the coded dual attack, but neither implements rotation amplification, so the measured 5-8 bit boundary remains a counterfactual. If those engineering layouts are ever composed with rotation amplification, the boundary becomes live with no further mathematical obstruction. We additionally formalize the adaptive-geometry frontier and show it lies outside the static absorption theorem while being absent from every audited production path. Finally, we publish a machine-readable estimator archaeology registry mapping which cost estimates assume rotation independence, which silently cap rotation counts, and which ignore rotations entirely. No published cost row requires correction, and no deployed parameter set is shown to be weaker than believed.
```

**Keywords:** `lattice cryptography, hybrid attacks, Ring-LWE, Module-LWE, concrete security, implementation audit`

**Category:** `public-key cryptography` (and `implementation` if a second is allowed)

## Timing note

No scientific reason to wait for Rotation-II's editorial review: the two papers are independent artifacts (cost-model recomputation vs. implementation audit), cross-references are already correct with Rotation-II cited as submitted, and simultaneous same-author preprints of distinct content are normal on ePrint. Submit whenever convenient. If Rotation-II posts first, optionally revise this one to add its ePrint number.

## After posting

1. Record the ePrint number in the vault backlog.
2. The pre-existing Rotation-II author-notification plan (rotation2 venue strategy) now covers Rotation-III naturally: the same authors (Hou-Jiang, Ogilvie) are the motivated readers of both.
3. lattice-estimator community issue stays queued behind author notification per the Rotation-II timeline.
