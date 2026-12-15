# The assumption nobody checked — and what happened when I checked it

*Draft blog post. Plain-language companion to the rotation-geometry research program. Post wherever you like; link from README when live.*

---

There's a strange comfort in cryptography: the security of the systems protecting everything from your bank details to government secrets often rests on cost estimates — numerical answers to the question "how expensive is the best known attack?" Those estimates come from mathematical models. And inside one widely used family of those models sat a statistical assumption that, as far as I could tell, nobody had ever checked end-to-end.

I spent the last while checking it. The answer turned out to be more interesting than "it's fine" or "it's broken." It's both, depending on something nobody writes down: how the software is written.

## The assumption

Some of the most important lattice problems in post-quantum cryptography involve secrets that are polynomials — and polynomials can be rotated. If you're attacking such a system with a "hybrid" attack (part guessing, part lattice solving), the ring structure gives you a bonus: instead of one shot at the target, you get up to *n* rotated shots, where *n* is the ring degree — sometimes tens of thousands.

How much does that help? The cost estimators used in the literature multiply out the hit probabilities as if each rotation were an independent coin flip: `1−(1−p)^n`. You've seen this formula since high school. It's the probability that at least one of *n* independent attempts succeeds.

Except the rotations aren't independent. They all act on the same secret, through the same guessed coordinates. Two rotations that overlap heavily tend to succeed or fail *together*. The independence formula isn't a theorem here. It's a convenience.

## Part I: the dependence is real

The first thing I did was confirm the obvious suspicion with exact enumeration on small parameters. Rotation hit events really do deviate from independence, and the deviation is controlled by the *geometry* of the guessed coordinate set — specifically, how much the set overlaps with its own cyclic shifts. Clustered or periodic layouts lose multiple bits of amplification relative to the formula. Random layouts don't.

So the dependence is real mathematics. But mathematics isn't cost. Between the hit probability and the attack's price tag sit decoding algorithms, enumeration search spaces, lattice reduction dominating runtime, and repetition counts that come in integers with sharp thresholds. A probability error can be amplified, absorbed, or inverted by that pipeline.

## Part II: the error doesn't move real numbers — unless the code is structured

The second part was the expensive one: I reproduced published estimator rows exactly, in the original authors' own pinned code, then recomputed three parameter rows end-to-end with corrected probabilities. Three rows, three different probabilistic regimes, two independent estimator lineages.

The verdict for every real cost estimate: **bit-identical**. Not close — identical. And the reasons turned out to be the most interesting part:

- In one regime, the union-of-rotations probability is dominated by its first-order term *np*, which doesn't involve overlaps at all. Independence isn't approximately right there; it's *exact*, because the regime discards every term that carries geometry.
- In the other regimes, the deviation is real but small, and the integer repetition threshold acts like a quantized wall: the cost only changes when the probability crosses an integer boundary, and the deviation never does.

But — and this is the part that matters — the same calculation with *structured* coordinate layouts is a different world. Contiguous guessed coordinates inflate the pairwise correlations by up to 10^14×, the union expansion collapses, and the attack loses **5 to 8 bits** of cost end-to-end, growing with ring degree. To put that in context: parameter-selection committees fight over single bits.

So independence is neither a theorem nor a catastrophe. It's an *implementation assumption* — true for randomized implementations, false for structured ones. Which raised the obvious question: what do real implementations actually do?

## Part III: auditing the actual software

The final part was a pure audit. I pinned and read 23 implementation targets: the actual GPU attack code, simulation harnesses, four estimator lineages, and the parameter-selection tooling of the major FHE libraries. For each, I extracted exactly how it chooses coordinates and orders rotations — random, structured, or adaptive — with file, line, and commit evidence.

The answer: **nobody in production uses structured geometry.** The one rotation-exploiting attack implementation in the wild re-randomizes its dropped columns every single iteration and scans all rotations exhaustively. It's faithful to the model. (There's one piece of code that looks alarming — it picks columns based on the secret — but it lives inside a test harness that validates the solver using an oracle. Real attackers don't get oracles. I flagged it explicitly so nobody misreads it.)

But the audit also found why this story isn't over. Two real implementations in the ecosystem — a hybrid attack artifact and a coded dual attack harness — *do* use contiguous coordinate layouts, chosen for ordinary engineering reasons. They're safe today, because neither one implements rotation amplification. The dangerous composition — structured layouts *times* rotation amplification — has never been built. But both ingredients exist in production-adjacent code, separated by one engineering decision. Nobody would ever do it on purpose. People compose optimizations by accident all the time.

## What I take from this

**First**, the negative result is the result. Published security estimates survive a genuinely adversarial audit, and now we know *why* — which is different from hoping.

**Second**, the ecosystem's safety is currently a matter of coincidence of engineering culture, not of documentation. The independence assumption is written down nowhere as a property of implementations. Neither is the fact that one major estimator silently caps the number of rotations it charges — by a cost ratio invisible to users — while another charges all of them. Two lineages are pricing two different attackers, and you can't tell from the papers.

**Third**, this is what a cost-model audit looks like when it can't end in a headline. There is no break here, no CVE, no emergency rotation of keys. ML-KEM is fine. Your FHE parameters are fine. What there is instead: a precisely measured boundary, a public registry of which estimator assumes what, and a monitoring baseline for the day someone bolts rotation amplification onto a memory-layout-optimized implementation because it benchmarks well.

Everything is public, pinned, and reproducible: code, data, audit registries, reproduction logs, and the papers themselves — [github.com/nikolas-sapa/rotation-geometry](https://github.com/nikolas-sapa/rotation-geometry). If you maintain lattice attack or estimation code, the registry is the useful part: you can look up exactly which rotation model produced the number you're quoting.

The formula was never a theorem. Now we know precisely when it's true, when it isn't, and what the software actually does. That felt worth the trouble.

---

*Nikolas Sapalidis, December 2025. Rotation-I: [DOI 10.5281/zenodo.25014883](https://doi.org/10.5281/zenodo.25014883). Rotation-II/III: repository releases v2.0.0/v3.0.1, ePrint submissions pending.*
