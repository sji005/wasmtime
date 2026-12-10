"""Export only the identity-checked binaries for identical local checker runs."""

import hashlib
import json
from pathlib import Path
import tarfile

from baseline_checker import verify


def main():
    identity = verify()
    output = Path("artifacts/local-checker")
    output.mkdir(parents=True, exist_ok=True)
    home_dir = Path.home()
    files = [f".flux/sysroot/{name}" for name in identity["files_sha256"]]
    files += [f".cargo/bin/{name}" for name in
              ("flux", "cargo-flux", "rustup", "rustc", "cargo", "z3", "fixpoint")]
    archive = output / "pinned-local-checker.tar.gz"
    with tarfile.open(archive, "w:gz") as bundle:
        for name in files:
            bundle.add(home_dir / name, arcname=name, recursive=False)
    receipt = {"compiler_identity": identity,
               "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
               "files_sha256": {name: hashlib.sha256((home_dir / name).read_bytes()).hexdigest()
                                for name in files},
               "scope": "Unmodified accepted artifacts and stock launchers/proxies only; no configuration, credentials or compiler patch"}
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
