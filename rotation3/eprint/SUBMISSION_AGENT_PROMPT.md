# Mission prompt for a browser-capable agent: submit Rotation-III to IACR ePrint

Everything the executing agent needs is in this file. Copy everything below the line into the other agent.

---

## Mission: submit the Rotation-III paper to IACR ePrint

Exactly one new submission. Nothing else on the account. Report the reference number back.

### Materials

- PDF to upload: `/Users/nikolassapalidis/scratch/rotation-iii-worktree/rotation3/eprint/main.pdf` — verify it exists before starting (8 pages, ~88 KB). If missing, fetch the identical file from the repository: `https://github.com/nikolas-sapa/rotation-geometry/raw/main/rotation3/eprint/main.pdf`
- Source and context if needed: `rotation3/eprint/` in `https://github.com/nikolas-sapa/rotation-geometry`

### Account

The user already has an IACR ePrint account with prior submissions. Use it. If an authenticated browser session already exists, use it. If login is required, STOP and hand the browser to the user to type credentials — never ask for, receive, or type the password yourself.

There is an unrelated submission already in editorial review on this account (Rotation-II, reference `xxxx/113996`). DO NOT revise, withdraw, amend, or even open it. This mission creates a NEW submission only. The published paper `2026/3290` is a different work — this submission is not a revision of it.

### Steps

1. Go to https://eprint.iacr.org/submit and start a new submission.
2. Fill the form with this exact metadata:

**Title:**
```
Rotation Geometry in Implementations of Hybrid Attacks on Ring/Module-LWE: An Implementation Reality Audit
```

**Authors:** Nikolas Sapalidis — affiliation "Independent researcher" — email `nikolas.sapalidis@gmail.com`

**Abstract:**
```
Cost estimators for rotation-amplified hybrid attacks on sparse Ring/Module-LWE price the amplified hit probability with the independent-union formula 1-(1-p)^n. Prior work established that this formula is mathematically false but operationally exact-or-absorbed for random dropped-column implementations, while structured (contiguous/periodic) layouts lose 5-8 bits of attack cost end-to-end. That result left one decisive question open: does any real hybrid-attack implementation actually use structured coordinate geometry? We answer it by auditing 23 pinned upstream targets spanning the attack, simulation, estimator, and parameter-selection ecosystem: the Hou-Jiang rotation-exploiting GPU attack, the Pulles GPU primal hybrid lineage, Ogilvie's mlwe-hybrids simulations, the g6k hybrid artifact, the coded dual attack verification harness, four estimator lineages, and the parameter-selection tooling of OpenFHE, HElib, Lattigo, and SEAL. Every coordinate-selection and rotation-ordering logic found is classified as random, pseudorandom, structured, or adaptive, with file, line, and commit evidence. The verdict is negative in the strong sense: no audited production rotation-exploiting implementation uses structured or adaptive dropped-coordinate geometry. The only rotation-exploiting attack implementation in the wild chooses fresh random columns per iteration and scans all rotations exhaustively; its secret-dependent column selection exists solely inside an oracle validation harness that no real attacker can instantiate. Two genuinely structured layouts do exist in the ecosystem, a contiguous guessed suffix in the g6k hybrid and a contiguous FFT/lattice split in the coded dual attack, but neither implements rotation amplification, so the measured 5-8 bit boundary remains a counterfactual. If those engineering layouts are ever composed with rotation amplification, the boundary becomes live with no further mathematical obstruction. We additionally formalize the adaptive-geometry frontier and show it lies outside the static absorption theorem while being absent from every audited production path. Finally, we publish a machine-readable estimator archaeology registry mapping which cost estimates assume rotation independence, which silently cap rotation counts, and which ignore rotations entirely. No published cost row requires correction, and no deployed parameter set is shown to be weaker than believed.
```

**Keywords:** `lattice cryptography, hybrid attacks, Ring-LWE, Module-LWE, concrete security, implementation audit`

**Category:** primary `public-key cryptography`. If a second category is allowed: `attacking/cryptanalysis` (or the closest available option such as "Attacks and cryptanalysis" or "Implementation").

**Optional free-text/comments field (only if one exists):**
```
Companion to a concurrent submission, "Rotation Geometry in Cost Models for Hybrid Attacks on Ring/Module-LWE: An End-to-End Audit" (in editorial review). All artifacts public and pinned at https://github.com/nikolas-sapa/rotation-geometry (release v3.0.1, DOI 10.5281/zenodo.25238770).
```

3. Upload the PDF.
4. Before final confirmation: screenshot or copy the review page. If any validation error appears, STOP and report it — do not improvise fixes.
5. Confirm the submission exactly once.

### Report back

- The submission reference number (format `xxxx/NNNNNN`)
- The confirmation text shown or emailed
- Any warnings the form raised

### Hard constraints

- Never handle the account password. Use an existing session or hand control to the user for login.
- Exactly one new submission. No revisions, withdrawals, or other edits anywhere on the account.
- If anything deviates from the expected form fields, STOP and report rather than improvising.
