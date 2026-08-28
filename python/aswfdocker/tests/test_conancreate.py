# Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Tests for conan create argv helpers used by Windows containers."""

import os
import tempfile
import unittest
from pathlib import Path

from aswfdocker import conancreate


class TestConanCreate(unittest.TestCase):
    def test_resolve_recipe_dir_without_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(conancreate.resolve_recipe_dir(tmp, "4.3.3"), tmp)

    def test_resolve_recipe_dir_with_config_yml(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "all").mkdir()
            (Path(tmp) / "config.yml").write_text(
                "versions:\n  1.13.2:\n    folder: all\n",
                encoding="utf-8",
            )
            self.assertEqual(
                conancreate.resolve_recipe_dir(tmp, "1.13.2"),
                str(Path(tmp) / "all"),
            )

    def test_conan_create_command_from_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {
                "ASWF_CONAN_HOME": tmp,
                "ASWF_PKG_NAME": "cmake",
                "ASWF_PKG_VERSION": "4.3.3",
                "ASWF_PKG_ORG": "aswftesting",
                "ASWF_CONAN_CHANNEL": "ci_common7",
                "ASWF_CONAN_PROFILE": "ci_common7_windows",
                "ASWF_PKG_DIR": tmp,
                "ASWF_CONAN_BUILD_MISSING": "--build=missing",
            }
            cmd = conancreate.conan_create_command_from_env(env)
            self.assertEqual(cmd[0:2], ["conan", "create"])
            self.assertIn("--build=missing", cmd)
            self.assertNotIn("--no-remote", cmd)
            profile = os.path.join(tmp, ".conan2", "profiles", "ci_common7_windows")
            self.assertIn(profile, cmd)
            self.assertIn("cmake", cmd)
            self.assertIn("4.3.3", cmd)
            self.assertIn("ci_common7", cmd)
            self.assertEqual(cmd[-1], tmp)
