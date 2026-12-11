#!/usr/bin/env python3
"""Run Chronos's portable release-quality verification matrix."""

from __future__ import annotations

import os
from pathlib import Path
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
NOXC = os.environ.get("NOXC", "noxc")
BACKENDS = ("llvm", "qbe")
FREESTANDING_MODULES = (
    "clock.nox",
    "cron.nox",
    "errors.nox",
    "events.nox",
    "executor.nox",
    "handler_registry.nox",
    "job.nox",
    "job_codec.nox",
    "local_cron.nox",
    "persistent_scheduler.nox",
    "policy.nox",
    "registry.nox",
    "scheduler.nox",
    "store.nox",
    "stored_cron.nox",
    "stored_dispatch.nox",
    "stored_once.nox",
    "stored_zoned_cron.nox",
    "time.nox",
    "timezone.nox",
    "timezone_civil.nox",
    "trigger.nox",
)
PROOF_EXPECTATIONS = {
    "proofs/background_command_model.nox": "7",
    "proofs/background_scheduler_ownership.nox": "background-scheduler-ownership-ok",
    "proofs/background_scheduler_wake.nox": "background-scheduler-wake-ok",
    "proofs/background_scheduler_lifecycle.nox": "background-scheduler-lifecycle-ok",
    "proofs/background_api_contract.nox": "background package API ok",
    "proofs/concurrency_model.nox": "5\ntask failed\ncancelled at await\n49995000",
    "proofs/indexed_due_order.nox": "b\na\nTrue",
    "proofs/limitations/background_language_fixes.nox": "released\nFalse True True\n7",
    "proofs/limitations/module_visibility_consumer.nox": "7\n9",
    "proofs/limitations/optional_job_fields.nox": "True True\n1000 1025",
    "proofs/limitations/default_policy_factory_consumer.nox": "default-argument",
    "proofs/limitations/cooperative_checkpoint.nox": "cancelled at checkpoint",
    "proofs/limitations/list_parameter_closure.nox": "recorded",
    "proofs/limitations/list_parameter_insert.nox": "7",
    "proofs/limitations/module_alias_shadow.nox": "1",
    "proofs/limitations/package_self_import.nox": "package self-import resolved",
    "proofs/limitations/pre_epoch_datetime.nox": "-432000000",
    "proofs/scheduler_sleep_probe.nox": "fast sleeper",
    "proofs/timezone/resolve_probe.nox": "timezone-prototype-ok",
    "proofs/timezone/local_cron_probe.nox": "local-cron-prototype-ok",
    "proofs/timezone/manual_scheduler_probe.nox": "timezone-scheduler-ok",
}
BENCHMARK_SOURCES = (
    "benchmarks/cron_benchmark.nox",
    "benchmarks/due_lookup_benchmark.nox",
    "benchmarks/timing_benchmark.nox",
)


def display_command(arguments: list[str]) -> str:
    if os.name == "nt":
        return subprocess.list2cmdline(arguments)
    return shlex.join(arguments)


def run(arguments: list[str], expected_output: str | None = None, *, timeout: int | None = None) -> str:
    print(f"+ {display_command(arguments)}", flush=True)
    completed = subprocess.run(
        arguments,
        cwd=ROOT,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=timeout,
    )
    output = completed.stdout.strip()
    if completed.returncode != 0:
        if output:
            print(output, file=sys.stderr)
        raise RuntimeError(
            f"command failed with exit code {completed.returncode}: "
            f"{display_command(arguments)}"
        )
    if expected_output is not None and output != expected_output:
        raise RuntimeError(
            f"unexpected output from {display_command(arguments)}\n"
            f"expected:\n{expected_output}\nactual:\n{output}"
        )
    print("  PASS", flush=True)
    return output


def sources(directory: str, pattern: str) -> list[Path]:
    return sorted((ROOT / directory).glob(pattern))


def relative(source: Path) -> str:
    return source.relative_to(ROOT).as_posix()


def main() -> int:
    version_output = run([NOXC, "version"])
    if version_output != "noxc 2.9.0":
        raise RuntimeError(f"Chronos CI requires Nox 2.9.0, got: {version_output}")

    test_sources = sources("tests", "*_test.nox")
    example_sources = sources("examples", "*.nox")
    if len(test_sources) != 21:
        raise RuntimeError(f"expected 21 test programs, found {len(test_sources)}")
    if len(example_sources) != 18:
        raise RuntimeError(f"expected 18 examples, found {len(example_sources)}")

    aggregate = run([NOXC, "test", "tests"])
    if "21 passed, 0 failed" not in aggregate:
        raise RuntimeError("aggregate test output did not report 21 passed, 0 failed")

    for backend in BACKENDS:
        for module, probe in (
            ("handler_registry", "private_handler_import.nox"),
            ("persistent_scheduler", "private_scheduler_import.nox"),
            ("exported_protocol_api", "private_protocol_import.nox"),
        ):
            rejected = subprocess.run(
                [NOXC, "check", "--backend", backend, f"proofs/limitations/{probe}"],
                cwd=ROOT, capture_output=True, text=True, timeout=30,
            )
            if rejected.returncode == 0 or "not part of the public API" not in rejected.stdout + rejected.stderr:
                raise RuntimeError(f"{backend}: {module} private export was not rejected as expected")
            print(f"  PASS {module} private API rejection ({backend})", flush=True)
        for source in test_sources:
            run([NOXC, "run", "--backend", backend, relative(source)])
        for source in example_sources:
            run([NOXC, "run", "--backend", backend, relative(source)])
        for proof, expected in PROOF_EXPECTATIONS.items():
            run([NOXC, "run", "--backend", backend, proof], expected, timeout=120)
        for benchmark in BENCHMARK_SOURCES:
            run([NOXC, "check", "--backend", backend, benchmark])

        for module in FREESTANDING_MODULES:
            run([NOXC, "check", "--backend", backend, "--profile", "freestanding", module])
    run([NOXC, "check", "system_clock.nox"])

    print(
        "Verified "
        f"{len(test_sources)} tests, {len(example_sources)} examples, "
        f"{len(PROOF_EXPECTATIONS)} runtime proofs, and "
        f"{len(FREESTANDING_MODULES)} freestanding modules on both backends; "
        f"type-checked {len(BENCHMARK_SOURCES)} benchmarks on both backends."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"verification failed: {error}", file=sys.stderr)
        raise SystemExit(1)
