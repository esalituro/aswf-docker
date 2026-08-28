# Windows Conan toolchain

This directory builds native **Windows** Conan packages inside Windows
containers. It is not generated from the Linux `ci-image-dockerfile.jinja2`
template: yum, gcc-toolset, CUDA, and clang-from-source do not apply.

## Requirements

- Windows Docker engine (Docker Desktop in Windows-container mode, or
  a Windows CI runner). WSL Linux Docker cannot run these images.
- Disk: Visual Studio Build Tools typically make a 10–20+ GB image.

## What is built here

Stage `ci-windows-conan` is Server Core LTSC 2022 plus VS 2022 MSVC,
a toolchain Python (for Conan/pip only), and Conan 2.

Stage `ci-conan-package-builder` copies recipes/settings and runs
`conan create` with the generated `*_windows` profiles
(`compiler=msvc`).

Do not compile clang or CPython from source in this image. Skip Qt,
PySide, OpenUSD, OSL, OpenVDB, MoonRay, and CUDA — those are a later
effort.

## Example

```bat
aswfdocker --verbose build --target-os windows --ci-image-type PACKAGE --group common-1 --version 7 --target cmake --target ninja --dry-run
```

Drop `--dry-run` on a Windows-container host to actually build. The
resulting package id should include `os=Windows` and `compiler=msvc`.
