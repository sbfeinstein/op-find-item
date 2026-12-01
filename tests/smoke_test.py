"""Smoke test an installed distribution's package and console entry point."""

import subprocess
from importlib.metadata import version


def main() -> None:
    expected_version = version("op-find-item")
    subprocess.run(["op-find-item", "--help"], check=True, capture_output=True, text=True)
    result = subprocess.run(["op-find-item", "--version"], check=True, capture_output=True, text=True)
    assert result.stdout.strip() == expected_version


if __name__ == "__main__":
    main()
