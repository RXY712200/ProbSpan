# Build, install, and consume

Requires C11/binary64, CMake >=3.16, compiler, and build tool. Runtime needs no
Python; Python is optional for checking committed fixture freshness.

## Clean checkout

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

Options: `BUILD_TESTING=ON` by default; `PROBSPAN_BUILD_EXAMPLES=OFF` by default.
Set the latter ON to compile/run the two simple public-API examples under CTest.
Set `CMAKE_DISABLE_FIND_PACKAGE_Python3=TRUE` for a C-only validation; every
runtime parity/contract test consumes committed C fixtures without Python.

Multi-configuration generators (Visual Studio) need `cmake --build build
--config Debug`, `ctest --test-dir build -C Debug`, and `cmake --install build
--config Debug`. Single-configuration generators select optimization with
`-DCMAKE_BUILD_TYPE=Debug` or Release at configure time. Unsafe floating flags
are unsupported; preserve the [numerical environment](NUMERICAL_CONTRACT.md).

Windows MinGW example from a terminal containing the compiler/build tool:

```sh
cmake -S . -B build -G "MinGW Makefiles" -DCMAKE_C_COMPILER=gcc
cmake --build build
ctest --test-dir build --output-on-failure
```

The library is deliberately static-only. Installed artifacts are the archive,
`include/probspan/probspan.h`, and package/target/version files in
`${CMAKE_INSTALL_LIBDIR}/cmake/ProbSpan`; GNUInstallDirs permits conventional
prefix/layout overrides. No private numerical headers are installed.

## Installed external project

```sh
cmake --install build --prefix /absolute/probspan-prefix
cmake -S tests/consumer -B consumer-build -DCMAKE_PREFIX_PATH=/absolute/probspan-prefix
cmake --build consumer-build
ctest --test-dir consumer-build --output-on-failure
```

Consumer CMake:

```cmake
find_package(ProbSpan 1.0 CONFIG REQUIRED)
add_executable(app main.c)
target_link_libraries(app PRIVATE ProbSpan::probspan)
```

The imported target supplies the installed include directory, C11 feature, archive,
and required math linkage. Version config permits compatible same-major requests. CMake sees numeric package version `1.1.0`. Use `PROBSPAN_VERSION_STRING` to distinguish `1.1.0` from the historical `1.1.0-rc.1` product string. Keep their installations in separate prefixes.
No source include directory is embedded in exported targets. The committed
consumer test uses only `<probspan/probspan.h>` and the installed package; it
neither adds source-tree include paths nor includes ProbSpan via add_subdirectory.
Consumers using add_subdirectory may also link the build-tree alias
`ProbSpan::probspan`, but that is a different consumption path.

For CI ASan/UBSan, configure C and executable linker flags with
`-fsanitize=address,undefined -fno-omit-frame-pointer` on a supporting toolchain,
and give the installed consumer the corresponding sanitizer linkage. Local
MinGW lacks these runtime libraries; the Linux sanitizer job supplies coverage.

## Production integration notes

The [Preview device-history reference](PREVIEW_DEVICE_HISTORY.zh-CN.md) is
available in a source checkout under `integrations/device_history/`.
Build its consumer separately against a clean `1.1.0` prefix for the strict or pooled path. The CMake consumer requires `1.1.0 EXACT` and the Python adapter checks the full product string `1.1.0`. NumPy and SciPy support
the caller-side standardization and reference tests. The root CMake build
installs only the C static library, public header and package configuration.

1. Pin a released Git commit or version tag and run the installed consumer test before integrating with a different compiler, CRT, architecture, or target ABI.
2. For downstream CMake projects, prefer an installed prefix with `find_package(ProbSpan 1.0 CONFIG REQUIRED)` and `ProbSpan::probspan`; do not include headers from `src/` or treat private numerical helpers as public.
3. Preserve binary64 and safe floating-point compiler options. The library is reentrant for independent calls, but a caller must not concurrently mutate the same output struct.
4. Linking the static archive copies code into the consumer binary; no ProbSpan service, runtime Python environment, database, or assets are required.

The root project installs only the public header, static archive and CMake package. License and contributor information live in the source release: [LICENSE](../LICENSE), [Contributing](../CONTRIBUTING.md). The development/release workflow is described in [RELEASING](RELEASING.md).

## Standalone Models package

The future ProbSpan v2.0.0 source distribution includes a separate CMake
project at models/. Configure and install it independently. The legacy
ProbSpan 1.1.0 install and ProbSpan::probspan target remain independently
usable. Both packages can occupy one prefix. See the
[Models build and consumer instructions](../models/README.md).


## D2.2 Models

The standalone Models archive installs `probspan_models/binomial_interval.h`. Its exported target carries platform math linkage and exposes the fixed-n interval API. See the [Models contract and example](../models/API.md).


## D2.3 Models

The Models export includes `<probspan_models/beta_predict.h>`. The installed consumer tests exercise an explicit update and a predictive probability. See [Models API](../models/API.md#explicit-beta-update-and-batch-prediction).


## D3.1 Models

The standalone Models install also exports `<probspan_models/standardize.h>`. The installed consumer exercises fixed-weight partial identification. See the [API example](../models/API.md#fixed-weight-target-standardization).


## D3.2 Models

The standalone package installs `<probspan_models/incidence.h>`. Its [Models API example](../models/API.md#competing-risk-cumulative-incidence) uses an explicit cohort and horizon.

## D3.3 Models

The Models install includes <probspan_models/forecast_scores.h>. Link ProbSpanModels::models. Both discovery orders exercise the [installed example](../models/tests/consumer/mixed.c). [F005](../models/API.md#paired-forecast-scoring)

<a id="dual-example"></a>
## Separate prefixes and installed example

Save the [complete example](IMPLEMENTATION_WALKTHROUGH.zh-CN.md#joint) as
`build/d42-example/main.c` and the following as its adjacent CMakeLists.txt.

```cmake
cmake_minimum_required(VERSION 3.16)
project(InstalledPair LANGUAGES C)
find_package(ProbSpan 1.1.0 EXACT CONFIG REQUIRED)
find_package(ProbSpanModels 2.0.0 EXACT CONFIG REQUIRED)
add_executable(pair main.c)
target_compile_features(pair PRIVATE c_std_11)
target_link_libraries(pair PRIVATE ProbSpan::probspan ProbSpanModels::models)
```

From the repository root with Ninja and a C11 compiler:

```sh
cmake -S . -B build/d42-v1 -G Ninja -DCMAKE_BUILD_TYPE=Release -DPROBSPAN_BUILD_EXAMPLES=ON
cmake --build build/d42-v1
cmake --install build/d42-v1 --prefix build/d42-install-v1
cmake -S models -B build/d42-v2 -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/d42-v2
cmake --install build/d42-v2 --prefix build/d42-install-v2
cmake -S build/d42-example -B build/d42-app -G Ninja "-DCMAKE_PREFIX_PATH=$PWD/build/d42-install-v1;$PWD/build/d42-install-v2"
cmake --build build/d42-app
build/d42-app/pair
```

Use fresh directories. Confirm both package directories in the app cache before
diagnosing a version mismatch. See the [inventory](SOURCE_MAP.zh-CN.md#assets).
