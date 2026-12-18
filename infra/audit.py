"""Audit tracked source locally and locked public registry dependencies."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def audit():
    reviewed = json.loads(Path("infra/scan_exceptions.json").read_text())
    scan = json.loads(
        subprocess.check_output(
            [
                "uvx",
                "--from",
                "detect-secrets==1.5.0",
                "detect-secrets",
                "scan",
                "--exclude-files",
                "scan_exceptions.json$",
            ]
        )
    )
    pending = []
    for path, findings in scan["results"].items():
        for finding in findings:
            if finding["hashed_secret"] not in reviewed.get(Path(path).as_posix(), []):
                pending.append((path, finding["line_number"], finding["type"]))
    if pending:
        raise SystemExit(f"Review possible secrets at {pending}")
    print("Tracked text scan passed with reviewed fixture and digest exceptions")
    with TemporaryDirectory() as directory:
        req = Path(directory) / "requirements.txt"
        subprocess.run(
            [
                "uv",
                "export",
                "--locked",
                "--no-emit-package",
                "productpulse-ml",
                "--no-hashes",
                "--no-annotate",
                "-o",
                str(req),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "uvx",
                "--from",
                "pip-audit==2.10.1",
                "pip-audit",
                "--disable-pip",
                "--no-deps",
                "-r",
                str(req),
            ],
            check=True,
        )


if __name__ == "__main__":
    audit()
