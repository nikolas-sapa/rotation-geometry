# Rotation-II venue and dissemination strategy

Honest assessment first: this is a methodological audit with a negative operational verdict and a security-relevant implementation boundary. That shapes everything below. Negative results do not get press coverage for breaking things, because they do not break things. The dissemination goal should be scientific credibility and implementer impact, not hype.

## What the work actually is (one paragraph, for all venues)

Rotation-amplified hybrid attacks on sparse Ring/Module-LWE assume that cyclic rotations give independent hit opportunities. Prior work ("Rotations Are Not Independent", v1) proved independence is mathematically false but left open whether the error matters. Rotation-II answers that question end-to-end: it reproduces published estimator rows exactly, discovers that the Hou–Jiang estimator internally caps rotations by cost balancing, and recomputes two real parameter rows with full cost accounting. In both rows, random implementations sit at or slightly better than the independence model, so published cost numbers survive. But the correction is not cosmetic in general: structured dropped-column layouts lose 5 to 8 bits end-to-end, and the loss grows with ring degree. Independence is therefore a silent implementation assumption, not a theorem.

## Venues in priority order

### 1. ePrint (IACR Cryptology ePrint Archive)

The natural home. The merged CRYPTO paper authors and the lattice-estimator community all read it. Recommended form: a standalone note, "Rotation Geometry in Cost Models for Hybrid Attacks: An End-to-End Audit", not a revision of v1. Package prepared locally in `rotation2/reports/`; the user decides on submission because authorship and accountability are personal.

### 2. Direct engagement with the affected authors

Highest-impact lowest-cost move. A polite technical note to the Hou–Jiang and Ogilvie teams pointing at the rotation-cap discovery and the boundary analysis serves science and visibility simultaneously. Their papers are the ones whose cost model is audited; they are the most motivated readers. Possible outcomes: citation, correction, collaboration, or a joint clarification. Draft in `rotation2/reports/` before any press activity.

### 3. lattice-estimator community issue / pull request

The estimator is the tooling the community actually uses. Filing a documentation issue (or PR) noting that `structure_leverage` assumes independent rotations and silently caps rotation count is concrete, useful, and citable. This is probably the single most consequential dissemination act for implementer impact.

### 4. Workshop and rump-session talks

- CHES rump session, PKC/Eurocrypt rump sessions: 5-minute format, ideal for a boundary warning.
- Lattice workshops (e.g. lattice-hackathon events, Oxford/lattice meetings): the exact audience.

### 5. Written public explanation

A personal blog post or note, written in plain language, linked from the repo README. This is what journalists and social media can actually pick up. No press outreach should happen before this exists.

### 6. Press coverage, realistic assessment

Mainstream or trade press (The Hacker News, Schneier's blog, Ars Technica) covers breaks and vulnerabilities. This work has no break. The only press-shaped hooks:

1. "The same mathematical assumption can cost 8 bits of security depending on how software is written" — an implementation-fragility story. Niche but real.
2. If a scan of real hybrid-attack implementations finds one using structured/sequential dropped columns, the story becomes concrete: "estimates in the wild are wrong for a reason nobody checked." That scan has not been done; it is the recommended next research step before any press pitch.

Premature press outreach would burn credibility. Recommended order: ePrint + author engagement first, community issue second, blog post third, press only if a real bad implementation is found or the authors engage publicly.

## What NOT to do

- Do not frame as a break of ML-KEM, ML-DSA, or FHE parameters. It is not one, and the cryptographic community punishes overclaiming permanently.
- Do not contact journalists before the ePrint/posting is public and the affected authors have had a chance to respond.
- Do not revise the v1 paper retroactively; Rotation-II is a separate artifact.

## Timeline suggestion

1. Public repo (done with this push).
2. ePrint package finalization, user submits.
3. Author notification concurrent with posting.
4. Community issue after any author feedback, or two weeks.
5. Blog post summarizing all of the above in plain language.
6. Rump talk submissions aligned with conference deadlines.
