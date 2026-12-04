#!/usr/bin/env python3
"""Verify optional framework examples without coupling frameworks to core."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
NOXC = os.environ.get("NOXC", "noxc")
NOX_VERSION = "2.2.126"
BACKENDS = ("llvm", "qbe")
INTEGRATIONS = (
    (
        "nyx",
        "8acc737cadf58e5f7529e91e3838c095bce3c8ad",
        "chronos nyx integration ready",
    ),
    (
        "aether",
        "eef4664b5c7a2f9ec4c3bea19004f6bbebbdc001",
        "chronos aether integration ready",
    ),
)


def display_command(arguments: list[str]) -> str:
    if os.name == "nt":
        return subprocess.list2cmdline(arguments)
    return shlex.join(arguments)


def run(
    arguments: list[str],
    cwd: Path,
    expected_output: str | None = None,
) -> str:
    print(f"+ {display_command(arguments)}", flush=True)
    completed = subprocess.run(
        arguments,
        cwd=cwd,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=180,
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


def prepare_package(destination: Path) -> str:
    destination.mkdir()
    for source in (*ROOT.glob("*.nox"), ROOT / "nox.json"):
        shutil.copy2(source, destination / source.name)
    (destination / "examples").mkdir()
    shutil.copy2(ROOT / "examples" / "poll.nox", destination / "examples" / "poll.nox")
    run(["git", "init", "-b", "main"], destination)
    run(["git", "add", "."], destination)
    run(["git", "-c", "user.name=Chronos Tests", "-c", "user.email=tests@example.invalid",
         "-c", "commit.gpgsign=false", "commit", "-m", "Chronos package fixture"], destination)
    return run(["git", "rev-parse", "HEAD"], destination)


def dependency(alias: str, package: Path, revision: str) -> dict:
    return {"alias": alias, "repo": str(package), "ref": revision, "require_signed_commit": False}


def write_manifest(workspace: Path, manifest: dict) -> None:
    (workspace / "nox.json").write_text(json.dumps(manifest) + "\n", encoding="utf-8")


def verify_lock(workspace: Path, expected: dict[str, str]) -> None:
    packages = json.loads((workspace / "nox.lock").read_text(encoding="utf-8"))["packages"]
    for alias, revision in expected.items():
        if [item["resolved"] for item in packages if item["alias"] == alias] != [revision]:
            raise RuntimeError(f"unexpected dependency resolution for {alias}")


def prepare_workspace(name: str, destination: Path, package: Path, revision: str) -> None:
    source = ROOT / "integrations" / name
    shutil.copy2(source / "main.nox", destination / "main.nox")
    shutil.copy2(source / "nox.lock", destination / "nox.lock")
    manifest = json.loads((source / "nox.json").read_text(encoding="utf-8"))
    manifest["requires"].append(dependency("chronos", package, revision))
    write_manifest(destination, manifest)


def prepare_consumer(workspace: Path, alias: str, package: Path, revision: str) -> None:
    workspace.mkdir()
    write_manifest(workspace, {"name": "chronos_consumer", "entry": "main.nox",
                               "requires": [dependency(alias, package, revision)]})


def fetch_consumer(workspace: Path, alias: str, revision: str) -> None:
    run([NOXC, "fetch"], workspace)
    verify_lock(workspace, {alias: revision})


def verify_consumer(workspace: Path, alias: str, package: Path, revision: str) -> None:
    prepare_consumer(workspace, alias, package, revision)
    cases = (
        ("examples/poll.nox", "main.nox", "before 0\nran notify.once scheduled 1250\nafter 1 True"),
        ("examples/cron_utc.nox", "cron_demo.nox", "2024-01-01 09:00:00 UTC\n2024-02-29 00:00:00 UTC"),
        ("examples/fixed_delay.nox", "fixed_delay_demo.nox", "cleanup 540\nnext monotonic deadline 590\nearly dispatches 0\ncleanup 590"),
        ("examples/background.nox", "background_demo.nox", "ran reminder\nbackground example ok"),
        ("proofs/background_api_contract.nox", "background_contract.nox", "background package API ok"),
        ("tests/api_contract_test.nox", "api_contract.nox", ""),
    )
    for source, filename, _ in cases:
        snippet = (ROOT / source).read_text(encoding="utf-8")
        (workspace / filename).write_text(snippet.replace("from chronos.", f"from {alias}."), encoding="utf-8")
    fetch_consumer(workspace, alias, revision)
    for backend in BACKENDS:
        for _, filename, expected in cases:
            run([NOXC, "run", "--backend", backend, filename], workspace, expected)


def verify_persistence_consumer(workspace: Path, alias: str, package: Path, revision: str) -> None:
    prepare_consumer(workspace, alias, package, revision)
    rules = Path("examples/persistence/iana_rules.nox")
    (workspace / rules.parent).mkdir(parents=True)
    for source, destination in (
        (Path("proofs/persistence/package_api_contract.nox"), Path("main.nox")),
        (rules, rules),
    ):
        snippet = (ROOT / source).read_text(encoding="utf-8")
        (workspace / destination).write_text(
            snippet.replace("from chronos.", f"from {alias}."), encoding="utf-8",
        )
    fetch_consumer(workspace, alias, revision)
    for backend in BACKENDS:
        database = workspace / f"{backend}.db"
        run(
            [NOXC, "run", "--backend", backend, "main.nox", "--", str(database)],
            workspace,
            "chronos persistence package API ok",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--consumer-alias", help="run only the standalone consumer with the given alias")
    mode.add_argument("--persistence-consumer", action="store_true", help="verify the optional SQLite and IANA package API")
    options = parser.parse_args()
    version = run([NOXC, "version"], ROOT)
    if version != f"noxc {NOX_VERSION}":
        raise RuntimeError(
            f"framework integrations require Nox {NOX_VERSION}, got: {version}"
        )

    with tempfile.TemporaryDirectory(prefix="chronos-package-test-") as temporary:
        root = Path(temporary)
        package = root / "package"
        revision = prepare_package(package)
        if options.persistence_consumer:
            for alias in ("chronos", "schedulelib"):
                verify_persistence_consumer(root / f"consumer-{alias}", alias, package, revision)
            print("Verified the optional Chronos persistence API under both aliases and backends.")
            return 0
        if options.consumer_alias:
            verify_consumer(root / "consumer", options.consumer_alias, package, revision)
            return 0
        for alias in ("chronos", "schedulelib"):
            verify_consumer(root / f"consumer-{alias}", alias, package, revision)
        for name, resolved, expected_output in INTEGRATIONS:
            workspace = root / name
            workspace.mkdir()
            prepare_workspace(name, workspace, package, revision)
            run([NOXC, "fetch"], workspace)
            verify_lock(workspace, {name: resolved, "chronos": revision})
            for backend in BACKENDS:
                run(
                    [NOXC, "run", "--backend", backend, "main.nox"],
                    workspace,
                    expected_output,
                )

    print(
        "Verified Chronos package API contracts and examples under canonical and custom aliases "
        "and locked Nyx/Aether integrations on LLVM and QBE."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as error:
        print(f"integration verification failed: {error}", file=sys.stderr)
        raise SystemExit(1)
