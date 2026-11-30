"""File inventory and durable writes for project workspaces."""

import hashlib
import json
import os
import stat
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

IGNORED_NAMES = frozenset({".git", ".hg", ".svn"})
CHUNK_SIZE = 1024 * 1024


class WorkspaceError(Exception):
    """An operation could not safely be completed."""


@dataclass(frozen=True)
class Tree:
    files: dict[str, str]
    directories: frozenset[str]


@contextmanager
def regular_file(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode):
            raise WorkspaceError(f"Expected a regular file: {path}")
        yield stream, info


def _read_file(path, target=None):
    digest = hashlib.sha256()
    with regular_file(path) as (stream, before):
        while block := stream.read(CHUNK_SIZE):
            digest.update(block)
            if target is not None:
                target.write(block)
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns
        ):
            raise WorkspaceError(f"File changed while it was being read: {path}")
    return f"{stat.S_IMODE(before.st_mode) & 0o777:03o}:{digest.hexdigest()}"


def fingerprint(path):
    try:
        return _read_file(path)
    except FileNotFoundError:
        return None


def walk_tree(root):
    if root.is_symlink() or not root.is_dir():
        raise WorkspaceError(f"Workspace folder is unavailable: {root}")
    files = {}
    directories = set()
    pending = [root]
    while pending:
        folder = pending.pop()
        with os.scandir(folder) as entries:
            for entry in entries:
                if entry.name in IGNORED_NAMES:
                    continue
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                if entry.is_dir(follow_symlinks=False):
                    directories.add(relative)
                    pending.append(path)
                elif entry.is_file(follow_symlinks=False):
                    files[relative] = _read_file(path)
                else:
                    raise WorkspaceError(f"Unsupported item in {root.name}: {relative}. "
                                         "Boughshift supports regular files and folders.")
    return Tree(files, frozenset(directories))


def checked_path(root, relative):
    path = PurePosixPath(relative)
    if (path.is_absolute() or path.as_posix() != relative or not path.parts or
            any(part == ".." or part in IGNORED_NAMES for part in path.parts)):
        raise WorkspaceError(f"Invalid workspace path: {relative}")
    if root.is_symlink() or not root.is_dir():
        raise WorkspaceError(f"Workspace folder is unavailable: {root}")
    current = root
    for index, part in enumerate(path.parts):
        current = current / part
        if current.is_symlink():
            raise WorkspaceError(f"Symbolic link in workspace path: {relative}")
        if index < len(path.parts) - 1 and current.exists() and not current.is_dir():
            raise WorkspaceError(f"Parent path is a file: {relative}")
    return current


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def make_parents(path):
    missing = []
    while not path.is_dir():
        missing.append(path)
        path = path.parent
    for folder in reversed(missing):
        folder.mkdir()
        sync_directory(folder.parent)


def copy_file(source, destination, expected, *, durable=False, prefix=".boughshift-"):
    if durable:
        make_parents(destination.parent)
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=prefix, dir=destination.parent)
    try:
        with os.fdopen(descriptor, "wb") as output:
            if _read_file(source, output) != expected:
                raise WorkspaceError(f"File changed since it was reviewed: {source}")
            os.fchmod(output.fileno(), int(expected.split(":", 1)[0], 8))
            if durable:
                output.flush()
                os.fsync(output.fileno())
        os.replace(temporary, destination)
        if durable:
            sync_directory(destination.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)


def copy_tree(source, destination, tree):
    destination.mkdir()
    for relative in sorted(tree.directories):
        (destination / relative).mkdir()
    for relative, fingerprint in tree.files.items():
        copy_file(checked_path(source, relative), destination / relative, fingerprint)
    if walk_tree(source) != tree:
        raise WorkspaceError(f"The source changed while being copied: {source}")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    descriptor, temporary = tempfile.mkstemp(prefix=".boughshift-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            json.dump(value, output, sort_keys=True)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
        sync_directory(path.parent)
    finally:
        Path(temporary).unlink(missing_ok=True)
