# Submission package: rotation-geometry

Prepared 2026-12-09. This file is operational metadata, not part of the research paper.

## Zenodo

Completed: release `v1.0.1` is archived as DOI [10.5281/zenodo.25014883](https://doi.org/10.5281/zenodo.25014883).

Metadata is already prepared in `../.zenodo.json` (repository root as `.zenodo.json`).

Suggested upload type:

```text
Publication / working paper
```

License note:

```text
Text, figures and data: CC BY 4.0
Code: MIT
```

If using Zenodo-GitHub integration:

1. Sign in to Zenodo with GitHub.
2. Enable the `nikolas-sapa/rotation-geometry` repository under Zenodo's GitHub integration.
3. Create or re-trigger a GitHub release after enabling it, or manually upload the release source archive.
4. Check that the DOI metadata matches `.zenodo.json`.
5. Add the Zenodo DOI back to `CITATION.cff`, README, and the ePrint publication metadata.

If uploading manually:

1. Download the GitHub release source archive.
2. Create a new Zenodo upload.
3. Upload the archive plus `paper/rotation-geometry-note.pdf`.
4. Paste metadata from `.zenodo.json`.

## IACR ePrint

Submission URL:

```text
https://eprint.iacr.org/submit
```

Required user-only input before submission:

```text
nikolas.sapalidis@gmail.com
```

The public email is taken from the contact page already published at nikolassapalidis.tech/contact.

### Title

```text
Rotations Are Not Independent: Coordinate Geometry in Hybrid Attacks on Ring/Module-LWE
```

### Authors

```text
Nikolas Sapalidis
```

### Suggested affiliation line for PDF

```text
Independent researcher
```

### Suggested contact line for PDF

```text
Email: nikolas.sapalidis@gmail.com
```

### Category

```text
Attacks and cryptanalysis
```

### Keywords

```text
lattice cryptography, Ring-LWE, Module-LWE, hybrid attacks, cryptanalysis, autocorrelation, post-quantum cryptography
```

### Abstract

Use exact contents of `paper/eprint-abstract.txt`.

### Publication information

Recommended answer, assuming no journal/conference version exists:

```text
Published nowhere else. Please update in the future if it is published elsewhere.
```

### License

Recommended:

```text
CC BY: Creative Commons Attribution
```

This matches the paper/data license. Code remains MIT in the repository.

### Details / additional public notes

```text
Reproducible artifacts, data, figures, verification harnesses, production-row audit, and integrity hashes are available at https://github.com/nikolas-sapa/rotation-geometry and https://nikolas-sapa.github.io/rotation-geometry/. Archival release v1.0.1 is available at https://doi.org/10.5281/zenodo.25014883.
```

### Message to editors

```text
This note is a methodological cryptanalysis artifact rather than a claimed break of deployed cryptography. It isolates the rotational-independence assumption in sparse Ring/Module-LWE hybrid attacks, gives exact counterexamples and pair laws, and reports the negative result that random coordinate sets are already close to optimal. A new production-row audit evaluates four published enhanced-hybrid rows under the located implementation's all-rotation random-column behavior. All experimental artifacts and verification scripts are public.
```

### Submission file

```text
paper/rotation-geometry-note.pdf
```

## Remaining hard blockers

1. Manually submit through IACR ePrint.
