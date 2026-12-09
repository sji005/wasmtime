#!/usr/bin/env python3
"""Build the approved historical Fixpoint source without changing its lock."""

import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD_ARGUMENTS = ["--no-terminal", "--lock-file=error-on-write", "build",
                   "--jobs=2", "--copy-bins"]


def main():
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise RuntimeError("Fixpoint source build requires x86-64 Linux")
    pins = json.loads((HERE / "pins.json").read_text())["fixpoint_build"]
    output = ROOT / "artifacts/fd-read/bootstrap/fixpoint"
    output.mkdir(parents=True, exist_ok=True)
    bin_dir = Path(os.environ.get("CARGO_HOME", str(Path.home() / ".cargo"))) / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    provenance = Path.home() / ".cache/fd-read-toolchain/fixpoint"
    report = {"status": "building", "mode": "source-build", "pins": pins,
              "commands": [], "binary_equivalence_to_historical_archive": False}

    def save():
        (output / "receipt.json").write_text(json.dumps(report, indent=2) + "\n")

    with (output / "build.log").open("w") as log:
        def run(command, cwd=None, env=None):
            command = list(map(str, command))
            report["commands"].append(command)
            save()
            print("+ " + " ".join(command), flush=True)
            log.write("+ " + " ".join(command) + "\n")
            log.flush()
            result = subprocess.run(command, cwd=cwd, env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            log.write(result.stdout)
            log.flush()
            print(result.stdout, end="", flush=True)
            if result.returncode:
                raise RuntimeError(f"Command failed ({result.returncode}): {command[0]}")
            return result.stdout.strip()

        try:
            with tempfile.TemporaryDirectory(prefix="fd-read-fixpoint-") as temp:
                work = Path(temp)
                stack = work / "stack"
                print("Downloading checksum-pinned Stack " + pins["stack_version"], flush=True)
                urllib.request.urlretrieve(pins["stack_url"], stack)
                if hashlib.sha256(stack.read_bytes()).hexdigest() != pins["stack_sha256"]:
                    raise RuntimeError("Stack executable checksum mismatch")
                stack.chmod(0o755)
                report["stack_version_output"] = run([stack, "--numeric-version"])
                if report["stack_version_output"] != pins["stack_version"]:
                    raise RuntimeError("Unexpected Stack version")
                source = work / "liquid-fixpoint"
                source.mkdir()
                run(["git", "init", "--quiet", source])
                run(["git", "remote", "add", "origin", pins["repository"]], cwd=source)
                run(["git", "fetch", "--depth=1", "origin", pins["revision"]], cwd=source)
                run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=source)
                if run(["git", "rev-parse", "HEAD"], cwd=source) != pins["revision"]:
                    raise RuntimeError("Fixpoint source revision mismatch")
                if run(["git", "rev-parse", "HEAD^{tree}"], cwd=source) != pins["tree"]:
                    raise RuntimeError("Fixpoint source tree mismatch")
                for path, expected in pins["config_git_blobs"].items():
                    if run(["git", "hash-object", path], cwd=source) != expected:
                        raise RuntimeError(f"Fixpoint configuration mismatch: {path}")
                    shutil.copy2(source / path, output / path)
                env = dict(os.environ, STACK_ROOT=str(work / "stack-root"))
                command = [stack, *BUILD_ARGUMENTS, "--local-bin-path", bin_dir,
                           "liquid-fixpoint:exe:fixpoint"]
                run(command, cwd=source, env=env)
                if run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=source):
                    raise RuntimeError("The Fixpoint build changed tracked source/configuration")
                compiler = run([stack, "--no-terminal", "--lock-file=error-on-write",
                                "path", "--compiler-exe"], cwd=source, env=env).splitlines()[-1]
                report["ghc_version"] = run([compiler, "--numeric-version"])
                (output / "ghc-info.txt").write_text(run([compiler, "--info"]) + "\n")
                report["ghc_sha256"] = hashlib.sha256(Path(compiler).read_bytes()).hexdigest()
                dependencies = run([stack, "--no-terminal", "--lock-file=error-on-write",
                                    "ls", "dependencies"], cwd=source, env=env)
                (output / "dependencies.txt").write_text(dependencies + "\n")
                # Recheck the complete tracked tree after all Stack commands.
                run(["git", "diff", "--exit-code", "HEAD"], cwd=source)
                solver = bin_dir / "fixpoint"
                report["version_output"] = run([solver, "--version"])
                if pins["revision"] not in report["version_output"]:
                    raise RuntimeError("Rebuilt solver does not identify the historical source revision")
                report["solver_sha256"] = hashlib.sha256(solver.read_bytes()).hexdigest()
                report["build_arguments"] = BUILD_ARGUMENTS
                report["target"] = "x86_64-unknown-linux-gnu"
                report["host"] = platform.platform()
                report["status"] = "built-controls-required"
                save()
            # Cache provenance with the executable; no GHC/dependency cache is needed.
            shutil.copytree(output, provenance, dirs_exist_ok=True)
        except Exception as error:
            report["status"] = "failed"
            report["error"] = str(error)
            save()
            raise
    # Copy the flushed/closed full log too.
    shutil.copy2(output / "build.log", provenance / "build.log")
    print("Built historical Fixpoint source; positive/negative controls are still required.", flush=True)


if __name__ == "__main__":
    main()
