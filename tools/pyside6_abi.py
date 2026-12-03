"""Cross-build CPython and stage the PySide6 ABI probe in the Wayland overlay."""

import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

from abi_inputs import install, loader_dependencies, verify


NATIVE = Path(__file__).resolve().parents[1] / "system/native"
PROFILE = NATIVE / "pyside6"
PREFIX = Path("/opt/rootweave-pyside6")
PLATFORM = Path("PySide6/Qt/plugins/platforms/libqwayland.so")
WHEEL_ELFS = (
    Path("PySide6/QtCore.abi3.so"),
    Path("PySide6/QtGui.abi3.so"),
    Path("shiboken6/Shiboken.abi3.so"),
    PLATFORM,
    Path("PySide6/Qt/plugins/wayland-shell-integration/libxdg-shell.so"),
)


def locked_inputs():
    source = (NATIVE / "sources.lock").read_text().splitlines()
    python, = (line for line in source if line.startswith("Python-") and ".tar.xz " in line)
    inputs = {}
    for line in (python, *(PROFILE / "inputs.lock").read_text().splitlines()):
        if not line or line.startswith("#"):
            continue
        name, digest, url = line.split()
        origin = urlsplit(url)
        if (not re.fullmatch(r"[a-f0-9]{64}", digest) or origin.scheme != "https"
                or origin.netloc not in {"www.python.org", "files.pythonhosted.org", "deb.debian.org"}
                or Path(origin.path).name != name or name in inputs):
            raise ValueError(f"Invalid PySide6 lock entry: {line}")
        inputs[name] = (digest, url)
    return inputs


def compile_python(work, source, extras, sysroot, cxx, runtime, evidence):
    host, target = work / "host", work / "target"
    host.mkdir()
    target.mkdir()
    cc = str(cxx).removesuffix("g++")
    shared = ["--disable-test-modules", "--without-ensurepip", "--with-pkg-config=no"]
    configure = [f"../{source.name}/configure", *shared]
    jobs = min(len(os.sched_getaffinity(0)), 8)
    local_zlib = work / "zlib"
    local_zlib.mkdir()
    (local_zlib / "libz.so").symlink_to(runtime / "usr/lib64/libz.so.1")
    env = {
        **os.environ,
        "CC": shlex.join([cc + "gcc", f"--sysroot={sysroot}"]),
        "CXX": shlex.join([str(cxx), f"--sysroot={sysroot}"]),
        "AR": cc + "ar", "RANLIB": cc + "ranlib", "READELF": cc + "readelf",
        "CFLAGS": f"-O2 -g0 -ffile-prefix-map={work}=/build/rootweave-pyside6",
        "ZLIB_CFLAGS": f"-I{extras}/usr/include",
        "ZLIB_LIBS": f"-L{local_zlib} -lz",
        "ac_cv_file__dev_ptmx": "yes", "ac_cv_file__dev_ptc": "no",
    }
    build_log = evidence / "pyside6-cpython-build.log"
    with build_log.open("w") as log:
        output = {"stdout": log, "stderr": subprocess.STDOUT, "check": True}
        try:
            subprocess.run(configure, cwd=host, env={**os.environ, "CFLAGS": "-O1 -g0"}, **output)
            subprocess.run(["make", f"-j{jobs}", "python"], cwd=host, **output)
            machine = subprocess.check_output(["gcc", "-dumpmachine"], text=True).strip()
            subprocess.run(
                [*configure, f"--build={machine}", "--host=x86_64-buildroot-linux-gnu",
                 f"--with-build-python={host}/python", f"--prefix={PREFIX}",
                 "--enable-shared", "--disable-ipv6"], cwd=target, env=env, **output,
            )
            subprocess.run(["make", f"-j{jobs}", "python", "sharedmods"], cwd=target, env=env, **output)
        except subprocess.CalledProcessError:
            print(build_log.read_text(errors="replace")[-6000:], flush=True)
            raise
    print("Source-built dynamic CPython staged")
    return target


def stage_python(source, target, runtime):
    prefix = runtime / PREFIX.relative_to("/")
    version = source.name.removeprefix("Python-").rsplit(".", 1)[0]
    stdlib = prefix / f"lib/python{version}"
    shutil.copytree(
        source / "Lib", stdlib,
        ignore=shutil.ignore_patterns("__pycache__", "test", "tests", "ensurepip", "idlelib", "tkinter"),
    )
    python = prefix / "bin/python3"
    library = runtime / f"usr/lib64/libpython{version}.so.1.0"
    install(target / "python", python)
    install(target / library.name, library)
    modules = sorted((target / "Modules").glob("*.cpython-*.so"))
    if not any(path.name.startswith("zlib.") for path in modules):
        raise RuntimeError("The target CPython build is missing its zlib extension")
    for path in modules:
        install(path, stdlib / "lib-dynload" / path.name)
    return python, library, stdlib


def stage_wheels(wheels, sysroot, runtime, site, python, library, evidence, work):
    # Keep the older test fixture's Qt libraries out of the inspection search.
    external = work / "external"
    external.mkdir()
    for path in (runtime / "usr/lib64").iterdir():
        if not path.name.startswith("libQt6"):
            (external / path.name).symlink_to(path)
    search = (runtime / "lib64", external, sysroot / "lib", sysroot / "usr/lib")
    images = (python, library, *(wheels / item for item in WHEEL_ELFS),
              *sorted((site.parent / "lib-dynload").glob("*.so")))
    payload = set(WHEEL_ELFS)
    loader = sysroot / "lib64/ld-linux-x86-64.so.2"
    for image, path in loader_dependencies(loader, search, images, evidence / "pyside6-loader.txt"):
        resolved = path.resolve(strict=True)
        if resolved.is_relative_to(wheels):
            payload.add(resolved.relative_to(wheels))
        elif path.name.startswith("libQt6"):
            raise RuntimeError(f"PySide6 resolved Qt outside its wheel: {path}")
        elif resolved.is_relative_to(sysroot):
            install(resolved, runtime / "lib64" / path.name)
        elif not resolved.is_relative_to(runtime):
            raise RuntimeError(f"Unexpected library for {image.name}: {path}")

    for package in ("PySide6", "shiboken6"):
        payload.update(path.relative_to(wheels) for path in (wheels / package).glob("*.py"))
    support = wheels / "PySide6/support"
    payload.update(path.relative_to(wheels) for path in support.rglob("*.py"))
    for item in sorted(payload):
        install(wheels / item, site / item)


def build(inputs, sysroot, cxx, runtime, evidence, debian_lib):
    inputs_lock = locked_inputs()
    with TemporaryDirectory(prefix="pyside6-") as directory:
        work = Path(directory)
        for name, (digest, _) in inputs_lock.items():
            shutil.copyfile(inputs / name, work / name)
            verify(work / name, digest)
        source, = work.glob("Python-*.tar.xz")
        subprocess.run(["tar", "-xf", str(source), "-C", str(work)], check=True)
        source = work / source.name.removesuffix(".tar.xz")
        extras, wheels = work / "extras", work / "wheels"
        for package in sorted(work.glob("*.deb")):
            subprocess.run(["dpkg-deb", "--extract", str(package), str(extras)], check=True)
        for package in sorted(work.glob("*.whl")):
            with ZipFile(package) as wheel:
                wheel.extractall(wheels)

        install(extras / "usr/lib/x86_64-linux-gnu/libGL.so.1", runtime / "usr/lib64/libGL.so.1")
        install(debian_lib / "libgthread-2.0.so.0", runtime / "usr/lib64/libgthread-2.0.so.0")
        target = compile_python(work, source, extras, sysroot, cxx, runtime, evidence)
        python, library, stdlib = stage_python(source, target, runtime)
        site = stdlib / "site-packages"
        stage_wheels(wheels, sysroot, runtime, site, python, library, evidence, work)
        install(PROFILE / "window.py", runtime / "usr/share/rootweave/qt-wayland/pyside6.py")
        readelf = str(cxx).removesuffix("g++") + "readelf"
        with (evidence / "pyside6-elf.txt").open("w") as report:
            subprocess.run([readelf, "-hlWdV", str(python), str(library),
                            *(str(site / item) for item in WHEEL_ELFS)], stdout=report, check=True)
    (evidence / "pyside6-inputs.sha256").write_text(
        "".join(f"{digest}  {name}\n" for name, (digest, _) in inputs_lock.items())
    )
    print("PySide6 and its private Qt runtime staged")
