# Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""
Main configuration and constants for aswfdocker
"""

import enum


class ImageType(enum.Enum):
    IMAGE = "image"
    PACKAGE = "package"


PUBLISH_DOCKER_ORG = "aswf"
TESTING_DOCKER_ORG = "aswftesting"
# this org is not valid, but this ensures that the test will not accidently pull an existing image
FAKE_DOCKER_ORG = "aswflocaltesting"

DOCKER_REGISTRY = "docker.io"

DEV_BUILD_DATE = "dev"
DEV_VCS_REF = "dev"

MAIN_GITHUB_ASWF_ORG = "AcademySoftwareFoundation"
MAIN_GITHUB_REPO_NAME = "aswf-docker"
MAIN_GITHUB_ASWF_DOCKER_URL = (
    f"https://github.com/{MAIN_GITHUB_ASWF_ORG}/{MAIN_GITHUB_REPO_NAME}"
)

CCI_GITHUB_ORG = "conan-io"
CCI_GITHUB_REPO_NAME = "conan-center-index"
CCI_DEFAULT_BRANCH = "master"

# pylint: disable=line-too-long
IMAGE_NAME_REGEX = r"(refs/tags/)?(?P<org>[a-z]+)/ci-(?P<package>package\-)?(?P<image>[a-z0-9_-]+)[:/](?P<version>[0-9\.a-z\-]+)"

ALL = "all"

TARGET_OS_LINUX = "linux"
TARGET_OS_WINDOWS = "windows"

ASWF_CONAN_HOME = "/opt/conan_home"
ASWF_CONAN_HOME_WINDOWS = "C:/conan_home"

LINUX_CONAN_DOCKER_TARGET = "ci-baseos-gl-conan"
WINDOWS_CONAN_DOCKER_TARGET = "ci-windows-conan"
WINDOWS_PACKAGE_DOCKERFILE = "packages/windows/Dockerfile"

# Do not compile these from source on Windows (prebuilt toolchains exist, or
# they are a later / separate effort). Package ids still differ by os/compiler.
WINDOWS_SKIP_SOURCE_PACKAGES = frozenset({"clang", "cpython"})
WINDOWS_HEAVY_STACK_PACKAGES = frozenset(
    {
        "qt",
        "pyside",
        "openusd",
        "osl",
        "openvdb",
        "moonray",
        "openrv",
    }
)
WINDOWS_SKIP_PACKAGES = WINDOWS_SKIP_SOURCE_PACKAGES | WINDOWS_HEAVY_STACK_PACKAGES


def conan_home(target_os: str) -> str:
    if target_os == TARGET_OS_WINDOWS:
        return ASWF_CONAN_HOME_WINDOWS
    return ASWF_CONAN_HOME


def conan_docker_target(target_os: str) -> str:
    if target_os == TARGET_OS_WINDOWS:
        return WINDOWS_CONAN_DOCKER_TARGET
    return LINUX_CONAN_DOCKER_TARGET


def conan_profile_name(channel: str, target_os: str) -> str:
    if target_os == TARGET_OS_WINDOWS:
        return f"{channel}_windows"
    return channel
