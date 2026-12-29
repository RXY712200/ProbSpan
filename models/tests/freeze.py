"""Run from the repository root in the pinned Python test environment."""
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

STABLE = "46ff21847c5522eb983d3f58e396354461a64f34"
PARENT = "0539524ecc2123fa800ee60420e3f2696a129af7"
ROOT_TESTS = {"probspan_" + name for name in """
decision_example provenance_example smoke api_contract oracle_parity large_numerics
decimal_parity analysis_parity state_parity state_fixture_freshness fixture_freshness
large_fixture_freshness decimal_fixture_freshness analysis_fixture_freshness""".split()}
MODEL_TESTS = {"models_" + name for name in
               "scores version binomial incidence standardize beta_predict".split()}


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def run(*args):
    print(">", *args, flush=True)
    start = time.monotonic()
    subprocess.run(args, check=True)
    print("seconds", time.monotonic()-start, flush=True)
    if os.name == "posix":
        import resource
        print("child peak RSS so far (bytes on Darwin, KiB on Linux)",
              resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)


def freeze():
    for rev, paths, count in [
        (STABLE, "src include tests cmake integrations oracle CMakeLists.txt", 71),
        (PARENT, "models/src models/include models/cmake models/CMakeLists.txt", 14)
    ]:
        def inventory(ref):
            return output("git", "ls-tree", "-r", ref, "--", *paths.split())
        original = inventory(rev)
        assert len(original.splitlines()) == count and original == inventory("HEAD")
        print("identical", rev, count)
    # Only these test plumbing files may differ from the accepted Models tests.
    changed = output("git", "diff", "--name-only", PARENT, "HEAD", "--", "models/tests")
    allowed = {"msvc_fixtures.cmake", "freeze.py", "fp_check.c", "version.c", "consumer/CMakeLists.txt",
               "install_matrix.py", "extrema.py"}
    assert all(path.removeprefix("models/tests/") in allowed for path in changed.splitlines()), changed


def check_tests(build, expected):
    tests = json.loads(output("ctest", "--test-dir", build, "-C", "Release",
                              "--show-only=json-v1"))["tests"]
    assert len(tests) == len(expected) and {t["name"] for t in tests} == expected
    run("ctest", "--test-dir", build, "-C", "Release", "--output-on-failure",
        "--no-tests=error")


def main():
    if not __debug__:
        raise RuntimeError("Python assertions required")
    cc, identity = sys.argv[1:3]
    head = output("git", "rev-parse", "HEAD")
    print("HEAD", head, "tree", output("git", "rev-parse", "HEAD^{tree}"),
          os.getenv("GITHUB_EVENT_NAME", "local"), platform.platform(), platform.machine(),
          platform.libc_ver(), sys.version, flush=True)
    assert head == os.getenv("EXPECTED_HEAD", head)
    freeze()
    run(sys.executable, "-m", "pip", "freeze")
    for key in ("CFLAGS", "LDFLAGS", "ASAN_OPTIONS", "UBSAN_OPTIONS"):
        print(key, os.getenv(key))
    with tempfile.TemporaryDirectory(prefix="ps41-") as tmp:
        space = Path(tmp)
        prefix = space / "prefix"
        suffix = ".exe" if os.name == "nt" else ""

        def build(source, name, *extras):
            directory = space / name
            run("cmake", "-S", source, "-B", directory, "-G", "Ninja",
                "-DCMAKE_BUILD_TYPE=Release", f"-DCMAKE_C_COMPILER={cc}",
                "-DCMAKE_INSTALL_LIBDIR=lib", "-DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF",
                "-DCMAKE_FIND_USE_SYSTEM_PACKAGE_REGISTRY=OFF", *extras)
            info = next(directory.glob("CMakeFiles/*/CMakeCCompiler.cmake")).read_text()
            assert f'set(CMAKE_C_COMPILER_ID "{identity}")' in info
            run("cmake", "--build", directory, "--config", "Release", "--parallel", "3", "--verbose")
            return directory

        hook = Path(__file__).with_name("msvc_fixtures.cmake").resolve().as_posix()
        root = build(".", "legacy", f"-DCMAKE_PROJECT_ProbSpan_INCLUDE={hook}", "-DPROBSPAN_BUILD_EXAMPLES=ON",
                     f"-DPython3_EXECUTABLE={sys.executable}")
        models = build("models", "models")
        check_tests(root, ROOT_TESTS)
        check_tests(models, MODEL_TESTS)
        run("cmake", "--install", root, "--config", "Release", "--prefix", prefix)
        run(sys.executable, "models/tests/install_matrix.py", "--generator", "Ninja", "--cc", cc)
        evidence = Path("build/d41-evidence")
        evidence.mkdir(parents=True, exist_ok=True)
        for family in ("interval", "beta", "standardize", "incidence", "scores"):
            probe = models / f"models_{family}_probe{suffix}"
            report = evidence / f"{family}.json"
            start = time.monotonic()
            with report.open("wb") as stream:
                subprocess.run([sys.executable, f"models/tests/qualify_{family}.py", probe],
                               stdout=stream, check=True)
            print(family, "qualifier seconds", time.monotonic()-start, report.read_text())
            if family == "standardize":
                exact = json.loads(report.read_text())
                assert exact["cases"] == 8371
                assert exact["input_sha256"] == "20cf3e4ef242ebacadb5857cf7fd362e9303083be7648d5d5931ab685f3af1b5"
                continue
            command = [sys.executable, "models/tests/extrema.py", family, probe, evidence]
            run(*command)
            saved = json.loads((evidence / f"{family}-witness.json").read_text())
            run(*command, next(iter(saved["witnesses"])))
        device = build("integrations/device_history", "device", f"-DCMAKE_PREFIX_PATH={prefix}")
        exe = str(device / ("device-history-v1" + suffix))
        os.environ["PROBSPAN_DEVICE_CONSUMER"] = exe
        run(sys.executable, "-B", "-m", "unittest", "-v", "integrations.device_history.test_device_history")
        run(sys.executable, "-B", "-m", "integrations.device_history.example", exe)


if __name__ == "__main__":
    main()
