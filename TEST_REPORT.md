# Verification report — 26 December 2026

- Downloaded upstream official v4.2.0 plugin ZIP through the GitHub release page. SHA-256 exactly matched the published digest 1108a9dbcb5f5c6c5742f44c0a3243a22dafbdf3dde9c598c76a643fb2774184.
- Python 3.12 / RDKit 2026.03.6 / Gradio 5.49.1 / Plotly 6.9.0.
- Both runtime data indices checked against upstream provenance hashes before use.
- 13 automated tests passed, including actual predictions, MOL import, missing references, solvent fallback marking, boron and malformed input rejection, CSV attribution, spectrum generation, app callback and invalid-input clearing.
- Local Gradio server returned HTTP 200; the Gradio client /predict endpoint returned five outputs for ethyl acetate 13C with 4/4 atoms matched.
- JavaScript syntax checked with node --check. Browser graphical interactions were not tested end-to-end in this environment.

## Real engine outputs (CDCl3)

| Compound | Nucleus | Observed prediction output (ppm) |
|---|---|---|
| Ethyl acetate | 1H | 4.17 (2H), 2.06 (3H), 1.285 (3H) |
| Ethyl acetate | 13C | 170.7, 60.4, 20.9, 14.4 |
| Benzene | 1H | 7.36 (6H) |
| Benzene | 13C | 128.5 |
| Ethanol | 1H | 3.7 (2H), 1.2 (3H); OH unsupported |
| Ethanol | 13C | Neither carbon matched; no guessed values |
| Acetone | 1H | 2.17 (6H) |
| Acetone | 13C | No matched values |

These values are actual output from the pinned reference engine, not independent experimental validation. The database's own coverage limitations remain.

This report documents the pre-publication testing. The browser-upload distribution preserves the verified upstream ZIP and extracts it at runtime; tests are at the repository root.
