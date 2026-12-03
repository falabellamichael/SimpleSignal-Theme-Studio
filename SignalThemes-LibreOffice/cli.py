"""Command-line entry point for SignalThemes-LibreOffice."""

from __future__ import annotations

import argparse
import json

from lo_installer import install_oxt, verify_installed
from oxt_builder import DEFAULT_OXT_PATH, build_oxt, validate_oxt


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="SignalThemes-LibreOffice",
        description="Build, validate, and install all 103 SignalThemes for LibreOffice.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--build-only",
        action="store_true",
        help="Build and validate SignalThemes-LibreOffice.oxt without installing.",
    )
    mode.add_argument(
        "--install",
        action="store_true",
        help="Install SignalThemes-LibreOffice.oxt via unopkg (building if missing).",
    )
    mode.add_argument(
        "--verify",
        action="store_true",
        help="Verify SignalThemes-LibreOffice registration via unopkg list.",
    )
    args = parser.parse_args()

    if args.verify:
        result = verify_installed()
        print(json.dumps(result, indent=2))
        if not result["ok"]:
            raise SystemExit(1)
        return

    if args.build_only:
        summary = build_oxt(DEFAULT_OXT_PATH)
        print(json.dumps(summary, indent=2))
        return

    if args.install:
        try:
            validate_oxt(DEFAULT_OXT_PATH)
        except Exception:
            build_oxt(DEFAULT_OXT_PATH)
        install_res = install_oxt(DEFAULT_OXT_PATH)
        print(json.dumps(install_res, indent=2))
        if install_res["returncode"] != 0:
            raise SystemExit(install_res["returncode"])
        return

    summary = build_oxt(DEFAULT_OXT_PATH)
    print(json.dumps(summary, indent=2))
    install_res = install_oxt(DEFAULT_OXT_PATH)
    print(json.dumps(install_res, indent=2))
    if install_res["returncode"] != 0:
        raise SystemExit(install_res["returncode"])


if __name__ == "__main__":
    main()
