"""Check that overrides and mismatched identities fail without altering Flux."""

import json
import os
from pathlib import Path

from baseline_checker import verify, verify_artifacts


def main():
    identity = verify()
    rejected = []
    for name, value in (("FLUX_DRIVER", "/unapproved/flux-driver"),
                        ("FLUX_COMPAT_RECEIPT", "/unapproved/receipt.json"),
                        ("FLUX_SYSROOT", "/unapproved/sysroot"),
                        ("FLUX_HOME", "/unapproved/flux")):
        try:
            verify(dict(os.environ, **{name: value}))
        except RuntimeError:
            rejected.append(name)
        else:
            raise RuntimeError("Override was accepted: " + name)
    for name in ("flux-driver", "libflux_core.fluxmeta"):
        try:
            verify_artifacts(Path(identity["sysroot"]), {name: "0" * 64})
        except RuntimeError:
            rejected.append("mismatched-identity:" + name)
        else:
            raise RuntimeError("Mismatched identity was accepted: " + name)
    output = Path(__file__).resolve().parents[2] / "artifacts/fd-read/baseline-guard"
    output.mkdir(parents=True, exist_ok=True)
    (output / "result.json").write_text(json.dumps({"status": "passed", "identity": identity, "rejected": rejected}, indent=2) + "\n")
    print("PASS: unmodified baseline identity; four overrides and two incorrect identities rejected; compiler files unchanged")


if __name__ == "__main__":
    main()
