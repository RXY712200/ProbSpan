# Requirements and compatibility

- C11 implementation and headers; C++ linkage guards for callers.
- IEEE-754 binary64 `double`, standard integer types, normal floating environment
  described in [numerical contract](NUMERICAL_CONTRACT.md).
- CMake >=3.16 for supported builds/packages. v1 ships **static-only**;
  `BUILD_SHARED_LIBS` does not create a shared library. No DLL export surface.
- Standard C and libm only. CMake propagates `m` on non-MSVC platforms.
- No runtime Python, SciPy, mpmath, database, UI, filesystem, network,
  environment-variable access, or library heap allocation.
- Odds parsing is ASCII and locale-independent. Runtime does not mutate locale;
  no global/static mutable state. Independent calls are naturally reentrant and
  thread-safe given separate outputs and stable supported floating environments.
  Shared caller buffers still require caller synchronization. No locks added.

Local candidate checks use Windows x64 MinGW GCC 16.2.0. The CI workflow defines
Windows MSVC, Linux GCC, Linux Clang, and macOS AppleClang jobs, plus Linux
GCC ASan/UBSan. A workflow definition is not verification evidence: use the
successful run on the exact candidate commit to establish which jobs passed.
No untested compiler/OS is claimed verified just because source is portable.
MSVC/GCC/Clang warning configuration is retained; fast-math is unsupported.

No operating-system API is used by runtime C. Portability still depends on the
compiler/libm and binary64 requirements; numerical tolerance rather than universal
libm bit identity is the contract. Extreme narrow posterior quantiles have
representable-x limitations; numerical failures are explicit status values.

## Compatibility commitments

Product macros identify `1.1.0` with numeric components 1, 1, 0. ABI, model, gate, and analysis versions remain 1. Released v1.0.0 is the compatibility baseline.
Result model/gate/analysis versions are independent and remain 1. Final v1
source/API names and meanings are frozen after release audit. Future changes
must distinguish implementation corrections from model changes and avoid
silently reinterpreting saved versioned results. Incompatible public changes
require an explicit ABI/API compatibility decision, not a struct layout guess.

ABI number 1 is not a promise of one binary layout across compilers, architectures,
or build settings. Rebuild static consumers with compatible headers/toolchains;
never serialize raw struct bytes. See [API persistence guidance](API.md#persistence-and-replay).

Source and accompanying documentation are licensed under the MIT License (see [LICENSE](../LICENSE)); third-party development tools retain their own licenses. A Git tag identifies the exact release commit; an independently rebuilt static library still depends on the consumer's own target toolchain and binary64 environment.

## Reproducibility versus cross-platform bit identity

The exact decimal parser has its own bit-exact contract, including tests under all four IEEE rounding modes. The **rest of the numerical library** uses the documented standard environment, elementary/Beta tolerances and exact decision-state comparisons. Cross-toolchain CTest success is concrete evidence for the tested machines, not a proof that arbitrary embedded libm implementations or non-default rounding/flush modes satisfy the same numerical envelope.

External language bindings should preserve `int32_t`, `int64_t`, `uint64_t`, `bool`, `double` and explicit enum mappings; they should not marshal whole structs as a version-independent binary serialization format. ABI version 1 describes this library's public contract generation, **not** universal C struct layout identity.

Current release support is a **static C11 library**. Shared/DLL distribution, non-default floating environments and additional target architectures are future work only if testing justifies a concrete supported contract; these capabilities are not silently promised by v1.0.

## Models package compatibility

ProbSpanModels 2.0.0 uses its own ABI generation 1, header namespace and
ProbSpanModels::models target. The compiled ps2_abi_version query refers to
that archive. Legacy ProbSpan 1.1.0 still provides ProbSpan::probspan and its
existing ABI 1. Same-major package matching is evaluated independently for
each package. The C targets require no Python runtime. See the
[installation matrix and same-toolchain object check](../models/README.md).


## D2.2 Models

Models ABI generation 1 includes the additive D2.2 interval API in its own namespace. The legacy package's 13 APIs and ABI are documented independently. See the [Models contract](../models/API.md).


## D2.3 Models

D2.3 adds two Models symbols and typed values under Models ABI 1. The legacy C ABI and F001 public contract retain their existing forms. See [Models API](../models/API.md).


## D3.1 Models

Models ABI 1 gains the additive `ps2_standardize_fixed` symbol. Its two result modes are distinct from legacy v1 and the existing Models inference calls. See the [Models API](../models/API.md).


## D3.2 Models

Models ABI 1 adds `ps2_cumulative_incidence` in the independent Models header namespace. See [Models API](../models/API.md).

## D3.3 Models

The new ps2_score_paired symbol belongs only to Models 2.0.0 ABI 1. Legacy 1.1.0 retains its own header and ABI. [F005](../models/API.md#paired-forecast-scoring)

## D4.1 installed compatibility checks

[Installation matrix](../models/tests/install_matrix.py) builds independent
Release trees and compares same-prefix manifests in both installation orders.
[Consumer](../models/tests/consumer/CMakeLists.txt) checks exact config directory,
imported include directories and archive path for both discovery orders.
The Models target exports m on Unix and MinGW and no extra link target on MSVC.
Missing-package and incompatible-major controls require the intended CMake
diagnostic. Historical main.c compiles once against the published 1.1.0 header
and links to the newly installed legacy archive using the same compiler and CRT
(/MD on MSVC). This tests a historical caller within a toolchain only.
The [freeze procedure](TESTING.md#d41-two-package-freeze) preserves independent
ABI generation 1 for both packages. [D4.1 evidence](IMPLEMENTATION_VALIDATION.zh-CN.md#freeze-map) applies to the accepted #28 freeze only. It does not establish interoperability across compilers or acceptance of a release.
