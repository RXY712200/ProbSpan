# Changelog

This file tracks published source/API contracts and significant compatibility corrections. Experimental fixture and reference changes do not implicitly create new model versions.

## 2.0.0 source distribution

Existing consumers can continue linking ProbSpan::probspan 1.1.0 unchanged.
Install ProbSpanModels::models 2.0.0 separately to opt into the seven new
entries. Each package has its own generation 1 ABI. No shared binary,
prebuilt platform package or Python environment is included.

Choose Wilson or Clopper–Pearson intervals for fixed independent trials,
explicit Beta prediction for exchangeable batches, fixed target weights
for stratified risks, or cumulative incidence for a common-origin cohort
with competing events and appropriate censoring assumptions. Paired Brier
and log losses compare the eligible shared observations only. They cannot
authenticate labels, correct selection bias or establish calibration.

Use direct binary64 evaluation, nearest-even rounding and gradual underflow.
Avoid fast math and contraction. See [numerical limits](docs/NUMERICAL_CONTRACT.md)
and [branches without isolated assertions](docs/IMPLEMENTATION_VALIDATION.zh-CN.md#branch-proof).
NumPy and SciPy support the optional device example outside the installed C libraries.

- Add a separate static target for fixed-n intervals, Beta update and prediction, fixed-weight bounds, competing risks and paired scores. Legacy ProbSpan stays at 1.1.0.
- Document [qualification and replay](docs/TESTING.md#d41-two-package-freeze) and [installed contents](docs/SOURCE_MAP.zh-CN.md#assets). F006 remains excluded.

## 1.1.0

- Carry forward the optional device-history reference evaluated in `v1.1.0-rc.1`. The installed static C library is separate.
- Set the public product string and both installed-consumer checks to `1.1.0`. The optional adapter rejects prerelease identities. CMake package version remains `1.1.0`, and ABI, model, gate, and analysis versions remain 1.

## 1.1.0-rc.1 (release candidate)

- Include the optional 100-hour device-history reference in the source distribution, with caller-side eligibility, strict and declared-compatible pooled history, and two-stratum standardization.
- Validate the optional consumer against the candidate installation. Relevant main pushes run the optional workflow. The installed C library has no Python dependency.
- Use product identity `1.1.0-rc.1` and numeric CMake package version `1.1.0`. ABI, model, gate, and analysis versions remain 1.

## 1.0.0 — 2026-10-20

First stable public source/API contract. See [the API reference](docs/API.md), [numerical contract](docs/NUMERICAL_CONTRACT.md) and [release procedure](docs/RELEASING.md).

- Extracted/reimplemented the author's frozen Probability Calibration Tool
  behavior at `a581f84ccd217ed45789b3566347255f56ffbeac` in portable C11.
- Subjective model, Jeffreys posterior, central credible interval, readiness gate.
- ASCII odds grammar and exact locale/rounding-mode-independent binary64
  decimal conversion, round-to-nearest ties-to-even.
- Independent event/complement EV intervals, robust margins, thresholds,
  odds-combination classifications, posterior threshold probabilities, relations.
- Authorized large-parameter numerical evaluation/reference corrections for
  demonstrably inconsistent frozen SciPy output; model formulas unchanged.
- Pure sticky provenance with old-exposure causality, raw identity, and rejection
  of unreachable compromised-without-exposure states.
- Complete versioned analysis value composition and explicit availability.
- Product version macros for 1.0.0 and ABI version 1.
- Reentrancy audit fix: private positive log-Gamma evaluation avoids libm's
  potentially shared signgam state; unchanged reference/tolerance parity required.
- Portability audit fix: positive-zero decimal reconstruction is explicit under
  downward rounding; Linux Clang exposed a signed-zero conversion artifact.
- Static-library install/export package `ProbSpan::probspan`, public examples,
  installed external consumer, and focused compiler/platform/sanitizer CI.
- Frozen-reference, corrected high-precision, bit-exact decimal, safety,
  composition, fixture freshness, stress, warning/static-analysis tests and docs.

No earlier ProbSpan releases are implied. The source is distributed under the MIT License; no runtime workflow, persistence, clock, or probability fusion is included.
