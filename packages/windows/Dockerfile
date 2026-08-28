# escape=`
# Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
#
# Windows Conan 2 toolchain + package builder.
# Requires the Windows Docker engine (not WSL Linux containers).
# See https://learn.microsoft.com/en-us/visualstudio/install/build-tools-container

FROM mcr.microsoft.com/windows/servercore:ltsc2022 AS ci-windows-conan

SHELL ["cmd", "/S", "/C"]

ARG ASWF_CONAN_VERSION
ARG ASWF_WINDOWS_PYTHON_VERSION=3.13.7
ARG ASWF_CONAN_HOME=C:/conan_home

ENV ASWF_CONAN_VERSION=${ASWF_CONAN_VERSION} `
    ASWF_WINDOWS_PYTHON_VERSION=${ASWF_WINDOWS_PYTHON_VERSION} `
    ASWF_CONAN_HOME=${ASWF_CONAN_HOME} `
    CONAN_HOME=${ASWF_CONAN_HOME}/.conan2 `
    CONAN_NON_INTERACTIVE=1 `
    PYTHONIOENCODING=UTF-8

# Visual Studio 2022 Build Tools with the C++ workload, CMake, and Git.
# Error 3010 means a reboot was requested; in a container that is success.
RUN curl -SL --output %TEMP%\vs_buildtools.exe https://aka.ms/vs/17/release/vs_buildtools.exe `
 && (start /w %TEMP%\vs_buildtools.exe --quiet --wait --norestart --nocache `
        --installPath "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools" `
        --add Microsoft.VisualStudio.Workload.VCTools `
        --add Microsoft.VisualStudio.Component.Git `
        --includeRecommended `
    || IF "%ERRORLEVEL%"=="3010" EXIT 0) `
 && del /q %TEMP%\vs_buildtools.exe

# Image Python is only for Conan and pip. VFX CPython is a later Conan package.
RUN curl -SL --output %TEMP%\python.exe https://www.python.org/ftp/python/%ASWF_WINDOWS_PYTHON_VERSION%/python-%ASWF_WINDOWS_PYTHON_VERSION%-amd64.exe `
 && %TEMP%\python.exe /quiet InstallAllUsers=1 PrependPath=1 Include_test=0 TargetDir=C:\Python `
 && del /q %TEMP%\python.exe

RUN python -m pip install --upgrade pip `
 && python -m pip install conan==%ASWF_CONAN_VERSION% PyYAML

WORKDIR C:/Users/ContainerAdministrator

COPY scripts/windows/entrypoint.cmd C:/aswf/entrypoint.cmd
ENTRYPOINT ["C:\\aswf\\entrypoint.cmd"]

#################### ci-conan-package-builder ####################
FROM ci-windows-conan AS ci-conan-package-builder

ARG ASWF_CONAN_HOME=C:/conan_home
ARG ASWF_CONAN_CHANNEL
ARG ASWF_CONAN_PROFILE
ARG ASWF_CONAN_BUILD_MISSING
ARG ASWF_CONAN_NO_REMOTE
ARG ASWF_CONAN_PUSH
ARG ASWF_PKG_NAME
ARG ASWF_PKG_ORG
ARG ASWF_PKG_VERSION

ENV ASWF_CONAN_HOME=${ASWF_CONAN_HOME} `
    CONAN_HOME=${ASWF_CONAN_HOME}/.conan2 `
    ASWF_CONAN_CHANNEL=${ASWF_CONAN_CHANNEL} `
    ASWF_CONAN_PROFILE=${ASWF_CONAN_PROFILE} `
    ASWF_CONAN_BUILD_MISSING=${ASWF_CONAN_BUILD_MISSING} `
    ASWF_CONAN_NO_REMOTE=${ASWF_CONAN_NO_REMOTE} `
    ASWF_CONAN_PUSH=${ASWF_CONAN_PUSH} `
    ASWF_PKG_NAME=${ASWF_PKG_NAME} `
    ASWF_PKG_ORG=${ASWF_PKG_ORG} `
    ASWF_PKG_VERSION=${ASWF_PKG_VERSION} `
    ASWF_PKG_DIR=${ASWF_CONAN_HOME}/recipes/${ASWF_PKG_NAME}

COPY packages/conan/settings ${ASWF_CONAN_HOME}/.conan2
COPY packages/conan/recipes ${ASWF_CONAN_HOME}/recipes
COPY python/aswfdocker/conancreate.py C:/aswf/conancreate.py

RUN python C:/aswf/conancreate.py

# Optional upload when ASWF_CONAN_PUSH is set by aswfdocker --push YES
RUN IF NOT "%ASWF_CONAN_PUSH%"=="" ( `
      conan upload --remote %ASWF_PKG_ORG% %ASWF_PKG_NAME%/%ASWF_PKG_VERSION%@%ASWF_PKG_ORG%/%ASWF_CONAN_CHANNEL% `
    ) ELSE ( `
      echo conan upload of package %ASWF_PKG_NAME% skipped `
    )
