@echo off
REM Copyright (c) Contributors to the aswf-docker Project. All rights reserved.
REM SPDX-License-Identifier: Apache-2.0
call "%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
if "%~1"=="" (
  cmd /S /C
) else (
  cmd /S /C "%*"
)
