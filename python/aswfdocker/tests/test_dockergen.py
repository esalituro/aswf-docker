# Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""
Tests for the utility commands
"""

import unittest
import logging

from click.testing import CliRunner

from aswfdocker import dockergen
from aswfdocker import index as aswf_index
from aswfdocker.cli import aswfdocker


class TestDockerGen(unittest.TestCase):
    def test_dockergen(self):
        dg = dockergen.DockerGen("base")
        self.assertTrue(dg.check_dockerfile())
        self.assertTrue(dg.check_readme())


class TestUtilsCli(unittest.TestCase):
    def setUp(self):
        self._log_handlers = logging.getLogger("").handlers
        logging.getLogger("").handlers = []
        self.maxDiff = None

    def tearDown(self):
        logging.getLogger("").handlers = self._log_handlers

    def test_cli_dockergen(self):
        runner = CliRunner()
        result = runner.invoke(aswfdocker.cli, ["dockergen", "--check", "-n", "base"])
        self.assertEqual(result.exit_code, 0, msg=f"output: {result.output}")
        lines = result.output.split("\n")
        # First two lines are for the requested image; subsequent lines are
        # for Conan profiles (always checked regardless of --image-name).
        self.assertTrue(lines[0].endswith("ci-base/Dockerfile is up to date"))
        self.assertTrue(lines[1].endswith("ci-base/README.md is up to date"))
        self.assertTrue(
            any("ci_common" in line and "profiles" in line for line in lines),
            "Expected Conan ci_common profile check lines in output",
        )
        self.assertTrue(
            any("vfx" in line and "profiles" in line for line in lines),
            "Expected Conan vfx profile check lines in output",
        )
        self.assertTrue(
            any("ci_common" in line and "_windows" in line for line in lines),
            "Expected Windows Conan ci_common profile check lines in output",
        )


class TestConanProfileGenWindows(unittest.TestCase):
    def test_windows_ci_common_profile_uses_msvc(self):
        gen = dockergen.ConanProfileGen("7", target_os="windows")
        path, content = gen._render()  # pylint: disable=protected-access
        self.assertTrue(path.endswith("ci_common7_windows"))
        self.assertIn("os=Windows", content)
        self.assertIn("compiler=msvc", content)
        self.assertIn("compiler.version=193", content)
        self.assertNotIn("GCC_INSTALL_DIR", content)

    def test_windows_vfx_profile_omits_unix_platform_tools(self):
        gen = dockergen.ConanProfileGen("2026", target_os="windows")
        path, content = gen._render()  # pylint: disable=protected-access
        self.assertTrue(path.endswith("vfx2026_windows"))
        self.assertIn("include(ci_common6_windows)", content)
        self.assertIn("imath/", content)
        self.assertIn("openexr/", content)
        self.assertIn("zlib/", content)
        self.assertNotIn("wayland/", content)
        self.assertNotIn("xorg/", content)
        self.assertNotIn("user.aswf:osl_clang_ref", content)
        self.assertNotIn("qt/*: qt/", content)
        self.assertNotIn("pyside/", content)
        self.assertNotIn("openusd/", content)
        self.assertNotIn("osl/", content)
        self.assertNotIn("openvdb/", content)

    def test_windows_profile_requires_msvc_version(self):
        idx = aswf_index.Index()
        self.assertTrue(
            dockergen.should_generate_windows_profile(idx.version_info("7"))
        )
        self.assertTrue(
            dockergen.should_generate_windows_profile(idx.version_info("2026"))
        )
        self.assertFalse(
            dockergen.should_generate_windows_profile(idx.version_info("2019"))
        )
