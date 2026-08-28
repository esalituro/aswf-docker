# Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""
Resolve a Conan recipe folder and build a ``conan create`` argv.

Used by the Windows package-builder image (no bash/yq) and unit-tested on Linux.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import List, Mapping, Optional

import yaml


def resolve_recipe_dir(pkg_dir: str, pkg_version: str) -> str:
    """Return the recipe folder for ``pkg_version``.

    CCI-style recipes keep a ``config.yml`` that maps versions to subfolders.
    Single-folder recipes (cmake, ninja) have no config and use ``pkg_dir``.
    """
    config_path = Path(pkg_dir) / "config.yml"
    if not config_path.is_file():
        return pkg_dir
    with config_path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    folder = data.get("versions", {}).get(pkg_version, {}).get("folder")
    if not folder:
        return pkg_dir
    return str(Path(pkg_dir) / folder)


def conan_create_command(
    pkg_dir: str,
    pkg_name: str,
    pkg_version: str,
    pkg_org: str,
    channel: str,
    profile: str,
    conan_home: str,
    build_missing: bool = False,
    no_remote: bool = False,
) -> List[str]:
    """Build the ``conan create`` argument list for a package."""
    recipe_dir = resolve_recipe_dir(pkg_dir, pkg_version)
    profile_path = os.path.join(conan_home, ".conan2", "profiles", profile)
    cmd = ["conan", "create"]
    if build_missing:
        cmd.append("--build=missing")
    if no_remote:
        cmd.append("--no-remote")
    cmd.extend(
        [
            "--profile:all",
            profile_path,
            "--name",
            pkg_name,
            "--version",
            pkg_version,
            "--user",
            pkg_org,
            "--channel",
            channel,
            recipe_dir,
        ]
    )
    return cmd


def conan_create_command_from_env(
    environ: Optional[Mapping[str, str]] = None,
) -> List[str]:
    """Build ``conan create`` argv from Dockerfile-style environment variables."""
    env = dict(os.environ) if environ is None else dict(environ)
    conan_home = env["ASWF_CONAN_HOME"]
    pkg_name = env["ASWF_PKG_NAME"]
    pkg_dir = env.get("ASWF_PKG_DIR", os.path.join(conan_home, "recipes", pkg_name))
    return conan_create_command(
        pkg_dir=pkg_dir,
        pkg_name=pkg_name,
        pkg_version=env["ASWF_PKG_VERSION"],
        pkg_org=env["ASWF_PKG_ORG"],
        channel=env["ASWF_CONAN_CHANNEL"],
        profile=env.get("ASWF_CONAN_PROFILE", env["ASWF_CONAN_CHANNEL"]),
        conan_home=conan_home,
        build_missing=bool(env.get("ASWF_CONAN_BUILD_MISSING")),
        no_remote=bool(env.get("ASWF_CONAN_NO_REMOTE")),
    )


def main() -> int:
    cmd = conan_create_command_from_env()
    print(" ".join(cmd), flush=True)
    completed = subprocess.run(cmd, check=False)
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
