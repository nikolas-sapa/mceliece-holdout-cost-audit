# Arithmetic Audit and a Sharpened Affine Bound for the 2026 Hold-Out Cost Estimates for Classic McEliece

**Nikolas Sapalidis**  
Independent researcher, Greece  
20 December 2026

Preprint draft. Not peer reviewed.

## Abstract

The 2026 hold-out distinguisher of Ghoshal, Ishai, Jain, and Sun (GIJS) and its follow-up key-recovery estimates have produced a live disagreement about whether the attack beats generic decoding for Classic McEliece. This note checks the arithmetic and parameter searches behind the main concrete tables. We reproduce GIJS Tables 2 and 3 from the stated formulas, verify the Table 2 parameter choices by exhaustive search over the stated inequalities, and reproduce the Classic McEliece team affine plaintext-recovery bound, including the quoted 2^116.80 minimum for `mceliece6960119`. Using an exact lowered-jet count lowers the affine vector-length minimum by 0.37 to 0.71 bits. We also reproduce the headline cost columns of Weis single-run table. One secondary discrepancy is found: the displayed V and Vf formulas in Weis carry an extra factor of two on the lower-order traffic terms; the printed table matches the formulas without that factor. The headline T and Tf numbers and the qualitative comparison are unchanged. This is an arithmetic and parameter-search audit, not a verification of the heuristic assumptions at full size.

## Key results

- GIJS ePrint 2026/1630 Tables 2 and 3 reproduce to the printed two decimals from the stated formulas.
- Exhaustive search over `d <= 60` confirms the published Table 2 parameter choices minimise `N` under conditions (6) and (7).
- The Classic McEliece team affine plaintext-recovery bound reproduces, including `2^116.80` at `l=4744`, `d=18`, `s=17`, `delta=46` for `mceliece6960119`.
- The team bound uses affine length `C(k_l+d,d)`, not the homogeneous `C(k_l,d)` used by GIJS. It is not a like-for-like bound on the homogeneous key-recovery estimates in GIJS Table 3.
- Using the exact jet count for the team lowering profile sharpens the affine minimum for `mceliece6960119` from `2^116.80` to `2^116.38` at `l=4755`, `d=18`, `s=17`, `delta=57`.
- Under the team cost formula `10(n-k)2^d V^2`, the `mceliece6960119` plaintext-recovery estimate moves from `2^265.6` to `2^264.7` bit operations.
- Weis ePrint 2026/1984 Table 4 headline `T` and `Tf` reproduce. The displayed `V` and `Vf` formulas carry a spurious factor 2 on `Lambda` and `Lambda_f`; Table 4 matches the corrected formulas.

## Files

- [paper/note.pdf](paper/note.pdf): six-page PDF note
- [paper/note.tex](paper/note.tex): LaTeX source
- [code/audit.py](code/audit.py): standard-library Python checker
- [code/RESULTS.txt](code/RESULTS.txt): captured checker output

## Reproduce

```sh
python3 code/audit.py
```

Expected final line:

```text
OVERALL: ALL STRUCTURAL CHECKS PASS
```

No third-party dependencies. About 25 to 30 seconds on the audit machine.

## Scope and non-claims

This is an arithmetic, parameter-search, and cost-model audit. It does not test the four heuristic assumptions in Weis 2026/1984, the rank and interpolation conjectures in GIJS 2026/1630, or full-size linear-algebra runs. It does not claim a new attack, a key recovery, or a change in Classic McEliece security level. The sharpened affine estimate remains larger than the homogeneous distinguisher and is not a replacement for the heuristic key-recovery analysis.


## AI disclosure

Prepared with AI assistance. The human author set the scope, checked the claims, and owns the final text. Every numerical claim is checked by the exact script in `code/audit.py`. The AI contribution is disclosed here as part of the artifact.

## Citation

```bibtex
@misc{sapalidis2026mcelieceaudit,
  author = {Nikolas Sapalidis},
  title = {Arithmetic Audit and a Sharpened Affine Bound for the 2026 Hold-Out Cost Estimates for Classic McEliece},
  year = {2026},
  howpublished = {GitHub preprint},
  note = {Preprint draft, not peer reviewed},
  url = {https://github.com/nikolas-sapa/mceliece-holdout-cost-audit}
}
```

## References

- A. Ghoshal, Y. Ishai, A. Jain, and N. Sun. Quasipolynomial Cryptanalysis of the McEliece Cryptosystem (or: PIR Meets McEliece). IACR Cryptology ePrint Archive, Report 2026/1630, revision 2026-12-16. https://eprint.iacr.org/2026/1630
- Classic McEliece team. Public reply on the NIST pqc-forum, 2026-08-21. https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/2kfyUnLObWQ/m/VajwIznSAAAJ
- S. A. Weis. Improving GIJS Key Recovery for Classic McEliece. IACR Cryptology ePrint Archive, Report 2026/1984, version 0.5, October 2026. https://eprint.iacr.org/2026/1984
- M.-J. O. Saarinen. Bit Operation Cost of "Holdout" Key-Recovery Attacks Against Classic McEliece. IACR Cryptology ePrint Archive, Report 2026/1786, 2026. https://eprint.iacr.org/2026/1786

## License

Code is MIT licensed. Original text, figures, and data are CC BY 4.0. See [LICENSE.md](LICENSE.md).
