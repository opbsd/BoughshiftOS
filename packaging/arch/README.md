# Boughshift package for Arch Linux

From a Git checkout on Arch, install the runtime and build dependencies and run
the build script as your regular user.

```sh
sudo pacman -S --needed base-devel git pyside6 qt6-wayland xdg-utils \
    python-build python-installer python-setuptools python-wheel desktop-file-utils
./packaging/arch/build.sh
sudo pacman -U dist/arch/boughshift-0.1.0-1-any.pkg.tar.zst
```

Launch **Boughshift** from the application menu or run `boughshift`. Use the
[Field Notes walkthrough](../../README.md#try-the-workflow) to check the installed
app. A file manager is needed to open trial folders. An installed browser can
render the included sample project.

The build script reads the recipe and app sources from a committed Git ref. Its
default ref is `HEAD`, and its default output directory is `dist/arch/`. Pass
both arguments to build another committed snapshot into a separate directory.
The script prints the revision and SHA-256 of the staged source archive. The
recipe verifies the archive, checks version agreement, builds a wheel using
Arch's Python tools, and runs the engine tests and desktop entry validator.

```sh
./packaging/arch/build.sh HEAD /tmp/boughshift-arch
```

This prototype package is for local verification. Release licensing and
signing are tracked in the [roadmap](../../ROADMAP.md).
