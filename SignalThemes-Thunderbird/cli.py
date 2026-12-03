"""Command-line entry point for SignalThemes-Thunderbird."""

from __future__ import annotations

import argparse
import json

from tb_installer import install_packages, verify_profile_installation
from tb_packager import DEFAULT_BUILD_DIR, build_all_packages, load_built_packages


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="SignalThemes-Thunderbird",
        description="Build, validate, and install all 103 SignalThemes-Thunderbird themes.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--build-only",
        action="store_true",
        help="Build and validate all 103 Thunderbird .xpi packages without installing.",
    )
    mode.add_argument(
        "--install",
        action="store_true",
        help="Install all 103 built .xpi packages into Thunderbird (building if needed).",
    )
    mode.add_argument(
        "--verify",
        action="store_true",
        help="Verify installed SignalThemes-Thunderbird themes in Thunderbird's profile.",
    )
    args = parser.parse_args()

    if args.verify:
        result = verify_profile_installation()
        print(json.dumps(result, indent=2))
        if not result["ok"]:
            raise SystemExit(1)
        return

    if args.build_only:
        built = build_all_packages(DEFAULT_BUILD_DIR)
        print(f"Built and validated {len(built)} SignalThemes-Thunderbird XPIs in {DEFAULT_BUILD_DIR}")
        return

    if args.install:
        try:
            built = load_built_packages(DEFAULT_BUILD_DIR)
        except Exception:
            built = build_all_packages(DEFAULT_BUILD_DIR)
        result = install_packages(built)
        print(json.dumps(result, indent=2))
        return

    built = build_all_packages(DEFAULT_BUILD_DIR)
    print(f"Built and validated {len(built)} SignalThemes-Thunderbird XPIs in {DEFAULT_BUILD_DIR}")
    result = install_packages(built)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
