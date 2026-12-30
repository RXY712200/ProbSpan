# Testing and authoritative references

## C-only tests

Configure/build/CTest from a fresh directory as in [build guide](BUILD_AND_INSTALL.md).
Committed fixtures contain expected values; no Python is needed to run C tests.
When Python is discovered, five fixture freshness tests are additionally registered.
With examples ON, two example executables are additionally tested.

| Test | Coverage |
|---|---|
| smoke | ABI and basic library use |
| api_contract | Product/ABI/model versions, NULL/status precedence, invalid enum/raw/count/odds, unchanged errors, availability, malformed provenance including in-place output |
| oracle_parity | 163 ordinary estimate/width/history/odds/domain vectors and 25 constants |
| large_numerics | 28 corrected histories, 140 CDF probes; 190 history stress cases, 570 quantiles, 950 primary CDF evaluations through INT64_MAX, bracket/complement/inverse invariants |
| decimal_parity | 41 exact-bit vectors, four rounding modes, comma locale; stdin mode for differential corpus |
| analysis_parity | 742 subjective, 166 ordinary history, 18 corrected threshold cases; 22 EV, 33 combination, 12 relation cases, safety and S-boundary checks |
| state_parity | 23 frozen provenance observations, in-place transitions, 926 composed results compared field by field with individual APIs, failure safety |
| installed consumer | Public-only find_package/imported-target consumption from installed prefix |

Fixtures and references from accepted Steps 1–4 are preserved. Discrete values
must match exactly; numeric tolerances remain in `oracle/numerical_policy.json`.
Do not regenerate oracle values from C or change expectations to fit a failure.

## Optional device-history reference

The [device-history guide](PREVIEW_DEVICE_HISTORY.zh-CN.md) describes how
to build a separate executable linked to the installed public library and
run the isolated Python tests and example. This suite is outside the root
CTest count and uses pinned dependencies specific to the reference.
The [assertion map](IMPLEMENTATION_VALIDATION.zh-CN.md#preview-device-history-validation)
identifies the synthetic records, independent numerical references and
fault injections. The optional workflow tests the exact PR head or push SHA.
Relevant C source, package/version, optional reference, and documentation changes
trigger it on main pushes and PRs. See [exact-revision verification](RELEASING.md#v110-stable-preparation) for reruns and manual validation.

## Exact development tools

Local candidate environment: Windows x64, GCC 16.2.0 (MSYS2 UCRT64), CMake 4.4.4,
Python 3.13.14, SciPy 1.18.1 in frozen reference environment, mpmath 1.3.0,
Ruff 0.16.10, uv 0.11.29. Installed consumers require only CMake/compiler,
not these development Python tools. CI runner compiler versions are reported
in each workflow configure log; use actual successful run logs for evidence.

## Frozen reference regeneration

Create a detached source checkout at exactly
`a581f84ccd217ed45789b3566347255f56ffbeac` with its development dependencies.
Generators check SHA and tracked cleanliness before importing that project's
`src`. Run the following in its environment, with absolute ProbSpan script paths
if the working directory is the frozen checkout:

```text
python oracle/generate.py --reference-root <frozen-checkout> --check
python oracle/generate_decimal.py --reference-root <frozen-checkout> --check
python oracle/generate_analysis.py --reference-root <frozen-checkout> --check
python oracle/generate_state.py --reference-root <frozen-checkout> --check
```

These verify original `v1_vectors.jsonl` (244 rows), exact decimal data (41),
Step 3 additions (920), and portable state observations (23). The state generator
executes isolated frozen application transitions only during development and
projects portable facts; no application runtime code enters the C library.

Relevant frozen regression suite:

```text
pytest tests/unit/core tests/integration/application/test_calculate.py tests/integration/application/test_recalculate.py tests/integration/application/test_revision_lock.py -q
```

## Corrected independent high-precision references

```text
uv run --with mpmath==1.3.0 python oracle/generate_large.py --check
uv run --with mpmath==1.3.0 python oracle/generate_large.py --verify-precision
uv run --with mpmath==1.3.0 python oracle/generate_threshold.py --reference-root <frozen-checkout> --check
```

80-digit generation checks all committed large historical and threshold
references. Separate 60-digit generation compares historical means, interval
bounds, and CDF expectations after binary64 rounding. Method, argument
representation, evidence of SciPy breakdown, and the unchanged numerical policy
are detailed in [numerical contract](NUMERICAL_CONTRACT.md). Threshold generation
executes frozen EV/gate code with only inconsistent numerical evaluators replaced
by independent high-precision values.

## Fixtures and exact decimal differential

From ProbSpan root:

```text
python tests/generate_fixtures.py --check
python tests/generate_large_fixtures.py --check
python tests/generate_decimal_fixtures.py --check
python tests/generate_analysis_fixtures.py --check
python tests/generate_state_fixtures.py --check
```

In the frozen reference environment:

```text
python tests/decimal_differential.py --reference-root <frozen-checkout> --executable <absolute-built-decimal-parity-executable>
```

The fixed-seed corpus has 6,099 cases, including remote midpoint perturbations
and 100,000-digit patterns; expectations execute the frozen parser and Python
conversion, not the C parser. Runtime parser allocation is still bounded by
midpoint representation rather than input length.

## Quality, portability, and sanitizer evidence

Local strong checks compile runtime/new tests/examples with C11, `-Wall -Wextra
-Wpedantic -Wconversion -Wshadow -Wstrict-prototypes -Werror -fanalyzer`.
Unchanged legacy oracle/smoke tests omit only Wconversion due existing count
conversions; they retain other warnings and static analysis. Python checks:

```text
ruff check --isolated --line-length 100 --target-version py313 oracle tests
ruff format --isolated --line-length 100 --target-version py313 --check oracle tests
```

The focused CI matrix configures, builds, tests, installs, and runs an external
consumer on Windows MSVC, Linux GCC/Clang, macOS AppleClang, plus Linux GCC with
ASan/UBSan. Local MinGW cannot link ASan/UBSan because runtime libraries are
absent; successful Linux sanitizer CI is required candidate evidence.
Never mark portability/sanitizers passed from workflow YAML alone, and never
suppress a finding or remove a failing platform to conceal a defect.

Final audit also inspects runtime allocation, globals, locale/I/O/environment
access, public application leakage, exported package paths, and unchanged
accepted reference/test data. Release approval requires review of the exact tagged commit and successful CI on that same commit. A green workflow does not substitute for verifying the model/fixture contracts, external consumer, or release metadata. See [the release checklist](RELEASING.md).

## Release evidence and review workflow

Release work should keep a reproducible trail: the final source SHA, a successful CI run on that exact SHA, the unchanged authoritative reference blobs, and the final docs/license/version status. The portable CI workflow is [`.github/workflows/ci.yml`](../.github/workflows/ci.yml). It exercises five jobs: Windows MSVC, Linux GCC, Linux Clang, macOS AppleClang and Linux GCC with ASan/UBSan. The installed consumer test verifies that only public installed headers and the exported CMake package are needed.

**Triage when a job fails:** (1) reproduce its configure/build command; (2) identify whether behavior or a compiler/ABI/locale assumption differs; (3) check discrete states separately from elementary and Beta tolerances; (4) preserve all frozen datasets; (5) repair source or platform integration rather than removing the failing target. If frozen SciPy is internally inconsistent in an extreme numeric region, follow the separately documented high-precision reference exception—not a silent oracle overwrite.

For contributions, follow [CONTRIBUTING.md](../CONTRIBUTING.md). For tagging and a GitHub Release, follow [RELEASING.md](RELEASING.md).


## D2.2 Models

For D2.2, the [independent qualifier](../models/tests/QUALIFICATION.md) checks the compiled Models probe with exact rational and high-precision references. The install matrix also executes the interval through the installed exported target.


## D2.3 Models

The [D2.3 qualifier](../models/tests/BETA_QUALIFICATION.md) checks the production probe against rational masses, high-precision log Beta and an independent recurrence. The package workflow runs it separately from the preserved D2.2 qualifier.


## D3.1 Models

The Models workflow runs the [D3.1 Fraction qualifier](../models/tests/STANDARDIZE_QUALIFICATION.md) on the branch head alongside F001–F002 and CTest.


## D3.2 Models

The Models workflow runs the [D3.2 rational and Decimal qualifier](../models/tests/INCIDENCE_QUALIFICATION.md), CTest and the installed consumer alongside F001–F003.

## D3.3 Models

The dual-package job runs models_scores and the [independent replay](../models/tests/SCORE_QUALIFICATION.md) on the checked-out head. Sanitizers exercise CTest. [F005](../models/API.md#paired-forecast-scoring)

## D4.1 two-package freeze

[Workflow](../.github/workflows/freeze.yml) and [driver](../models/tests/freeze.py)
qualify an immutable head against legacy 46ff21847c5522eb983d3f58e396354461a64f34
and provisional Models 0539524ecc2123fa800ee60420e3f2696a129af7.
Run from a clean checkout with full history, Ninja and Python 3.13 in a fresh environment.

```sh
python -m pip install -r models/tests/qualification-requirements.txt -r models/tests/beta-requirements.txt -r integrations/device_history/requirements.txt
CFLAGS="-Wall -Wextra -Wpedantic -fno-fast-math -ffp-contract=off" python -u models/tests/freeze.py gcc GNU
```

For Linux Clang use clang Clang, for Apple use clang AppleClang.
From an x64 MSVC developer shell set CFLAGS to /W4 /fp:strict /std:c11
and use cl MSVC. The workflow sets sanitizer CFLAGS and LDFLAGS together
for all projects and the historical object. ASan leak detection and UBSan
halt on findings in this Linux lane. The C library consumers remain standalone.
NumPy and SciPy (BSD family) and mpmath (BSD) are test-only for this gate.

Expect identical 71 and 14 inventories, 14 root tests and six Models tests,
installation and historical-object confirmation, five qualifier reports and
15 optional Python tests followed by example JSON. Any exception or failed
process fails the lane. Use the first failing command in validation.log.
Replay a qualifier with its printed command after rebuilding the corresponding
probe in a persistent build directory as described in its qualification note.
Temporary build paths expire. The runner records wall seconds per subprocess
and cumulative child peak RSS on POSIX. This includes compilers and Python.
The measurement does not isolate production workspace.

The event SHA can differ from a PR merge checkout. Verify HEAD, tree, run
attempt and artifact digest independently. Inspect freeze.log if failure
precedes the driver. Cancellation may prevent artifact upload. Required lanes
are GCC, Clang, sanitized GCC, MSVC and AppleClang. Missing lanes block readiness.
Green legacy jobs cannot substitute for the Models qualifiers.

MSVC run 52547344579 reported C2099 at the static odds fixture under
/fp:strict. The [test hook](../models/tests/msvc_fixtures.cmake) selects
/fp:precise only for the three translation units including the legacy
oracle or analysis fixtures. Inspect the verbose compile commands for
these files and for src/odds.c separately. Both production archives
retain strict mode. The fixture bytes and all comparisons stay frozen.

### D4.1 extrema evidence and replay

On 2026-12-29 the original [push](https://github.com/RXY712200/ProbSpan/actions/runs/52547939493)
and [PR](https://github.com/RXY712200/ProbSpan/actions/runs/52547955161) eventually
completed all five lanes at a574e0b5f2a9e057919383ab1e44390d8e099ee8.
Each Windows log shows six D9025 overrides, three readers in each of two builds.
Those historical reports retain aggregate values only.

[freeze.py](../models/tests/freeze.py) runs every frozen qualifier first for
its family, storing stdout in build/d41-evidence/FAMILY.json. The separate
[extrema.py](../models/tests/extrema.py) imports the generators and independent
math functions from the provisional #27 snapshot. It evaluates a second
probe stream and compares all applicable maxima directly with the original
JSON numbers. It never estimates an expected loss from a probe result.
F003 retains its exact comparisons and digest without an extrema file.
The Actions artifact freeze-INDEX-ATTEMPT includes available JSON even on
failure, subject to GitHub retention. Download before expiry. Use a separate
directory per lane and replay with that lane's toolchain and pinned dependencies.

Rebuild from the same revision with the strict flags above. With the evidence
JSON files in build/d41-evidence, run from the repository root:

```sh
cmake -S models -B build/replay -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/replay
python models/tests/extrema.py interval build/replay/models_interval_probe build/d41-evidence grid_wilson.upper.max_endpoint_abs
python models/tests/extrema.py beta build/replay/models_beta_probe build/d41-evidence grid.max_log_abs
python models/tests/extrema.py incidence build/replay/models_incidence_probe build/d41-evidence S.absolute_error
python models/tests/extrema.py scores build/replay/models_scores_probe build/d41-evidence weight_abs
```

Use .exe suffixes on Windows. Expected UCRT64 index/error pairs in order:
102/2.220446049250313e-16, 1430/3.5419834610614515e-12,
242/3.7007397145368184e-11 and 138/1.9119872758670475e-16.
These examples describe one environment. Other lanes compare to their own
reports. Selecting a metric reruns its full family in a fresh process to
verify maximality and tie ordering before printing the witness. Omitting
the metric writes evidence and exercises corruption controls.

Protocol hashes are SHA-256 over ordered ASCII probe records with one LF
per line, no BOM, no CR and no deduplication. Labels are manifest keys
outside the wire bytes. F001 sends method, k, n, alpha.hex(), side, then
42 coverage rows reused at two truths. Grid/challenge/coverage counts are
750/42/42. F002 sends a.hex(), b.hex(), events, nonevents, N, k in grid
then challenge order (2104/8), then complete increasing k sequences for
(2,3,10), (1,1,10), (1,5,10000), lengths 11/11/10001.
The companion reconstructs the local challenge and normalization lists
including the 192-bit midpoint search. STREAMS fixes full hashes and counts.
F004 retains the integer cohort protocol. F005 retains seed 330057,
decimal round-trip tokens, pattern length and original multiplicity.

FAMILY-witness.json contains streams (count and SHA-256), special states,
and witnesses keyed by metric. Each entry binds generator revision, family,
partition, slot, zero-based index, input digest, status, observed and reference
strings, criterion, units and numeric error. Index is global for F001/F004/F005,
partition-local for Beta grid/challenge and block ordinal for normalization.
Long payloads use null input and regenerate from that recipe. Normalization
uses the complete block. The first equal reported value wins after conversion
to the original reporting precision. Empty subnormal partitions are inapplicable.
A zero-step subnormal comparison is observable. The special section retains
examples of rounded zero, midpoint rejection and nonfinite score states.

The full-family replay costs another bounded scan plus reference evaluation.
Million-row payloads exist transiently in memory. JSON stores bounded recipes.
POSIX peak RSS is the running child-process maximum including builds and
reference Python. Windows lacks this resource API in the driver. Use wall
seconds there. Any missing required result, changed digest, disagreement,
truncation, disabled assertions or failed process blocks qualification.
Preserve both reports when diagnosing an error. Never refresh a pin to fit it.

## Reading qualification evidence after D4.1

The five family notes above preserve the original experiments. Use the
[assertion and retry ledger](IMPLEMENTATION_VALIDATION.zh-CN.md#freeze-map)
for the repaired evidence. Compare the two inventory lines before interpreting
metrics. A clean diff against #28 outside Markdown proves source continuity,
not execution on a later head. The [installed pair](BUILD_AND_INSTALL.md#dual-example)
also exercises both package searches outside the build trees.
