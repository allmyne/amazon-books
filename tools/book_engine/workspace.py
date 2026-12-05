"""Project-relative I/O shared by the engine and its entry points."""

from contextlib import contextmanager
import errno
import hashlib
import json
import os
from pathlib import Path
import stat

ROOT = Path(__file__).absolute().parents[2]


class EngineError(ValueError):
    def __init__(self, rule, location, observed, expected, status="FAIL"):
        self.finding = dict(rule=rule, location=str(location), observed=observed,
                            expected=expected, status=status)
        super().__init__(f"{rule} at {location}: observed {observed!r}, expected {expected!r}")


def require(condition, rule, location, observed, expected, status="FAIL"):
    if not condition:
        raise EngineError(rule, location, observed, expected, status)


def verify_workspace():
    cwd = Path.cwd().resolve(strict=True)
    require(cwd.is_relative_to(ROOT), "workspace.cwd", cwd, str(cwd),
            "the physical repository root or a descendant", "BLOCKED")


def components(name):
    verify_workspace()
    require(isinstance(name, str) and name and "\\" not in name and "\0" not in name,
            "workspace.path", name, name, "a portable repository-relative path")
    relative = Path(name)
    protected = {".git", ".agents", ".codex", ".aws", ".ssh", ".venv", "secrets", "credentials.json"}
    require(not relative.is_absolute() and relative.parts
            and not any(part == ".." or part in protected
                        or part.startswith((".env", "credentials.local."))
                        or part.endswith((".key", ".pem", ".p12", ".pfx"))
                        for part in (entry.casefold() for entry in relative.parts)),
            "workspace.path", name, name, "a project-relative path without protected components")
    return relative.parts


def stat_at(parent, leaf):
    try:
        return os.stat(leaf, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return None


def entry_at(parent, leaf, location):
    entry = stat_at(parent, leaf)
    require(entry is None or not stat.S_ISLNK(entry.st_mode),
            "workspace.symlink", location, leaf, "a path without symbolic links")
    return entry


def workspace_flags():
    require(hasattr(os, "O_NOFOLLOW") and hasattr(os, "O_DIRECTORY")
            and {os.open, os.mkdir, os.stat} <= os.supports_dir_fd
            and os.stat in os.supports_follow_symlinks, "workspace.capability", "filesystem",
            os.name, "descriptor-relative no-follow file operations", "BLOCKED")
    return os.O_NOFOLLOW


@contextmanager
def directory(parts, location):
    flags = os.O_RDONLY | workspace_flags() | os.O_DIRECTORY
    parent = os.open(ROOT, flags)
    try:
        for component in parts:
            try:
                child = os.open(component, flags, dir_fd=parent)
            except OSError as error:
                if error.errno in {errno.ENOENT, errno.ELOOP, errno.ENOTDIR}:
                    entry_at(parent, component, location)
                    raise EngineError("input.exists", location, component, "existing directory",
                                      "BLOCKED") from error
                raise
            os.close(parent)
            parent = child
        yield parent
    finally:
        os.close(parent)


def check_entry(entry, kind, name):
    if kind == "new":
        require(entry is None, "workspace.output", name, "existing destination", "a new destination")
    else:
        matches = stat.S_ISREG if kind == "file" else stat.S_ISDIR
        require(entry is not None and matches(entry.st_mode), "input.exists", name,
                "missing or wrong type", kind, "BLOCKED")


def path(name, *, kind="file"):
    """Check a project path. Engine reads and writes also bind their opens to descriptors."""
    parts = components(name)
    with directory(parts[:-1], name) as parent:
        check_entry(entry_at(parent, parts[-1], name), kind, name)
    return ROOT.joinpath(*parts)


def read_file(parts):
    name = "/".join(parts)
    with directory(parts[:-1], name) as parent:
        leaf = parts[-1]
        check_entry(entry_at(parent, leaf, name), "file", name)
        try:
            descriptor = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        except OSError as error:
            if error.errno == errno.ELOOP:
                raise EngineError("workspace.symlink", name, leaf, "a regular file without symbolic links") from error
            raise
        with os.fdopen(descriptor, "rb") as source:
            check_entry(os.fstat(source.fileno()), "file", name)
            return source.read()


def write_new_file(parent, leaf, data):
    descriptor = os.open(leaf, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         mode=0o644, dir_fd=parent)
    with os.fdopen(descriptor, "wb") as target:
        target.write(data)


def write_output(name, data):
    """Create one file or a directory of flat files without following output links."""
    parts = components(name)
    if isinstance(data, dict):
        for leaf in data:
            require(components(leaf) == (leaf,), "workspace.output_name", name, leaf, "a flat filename")
    with directory(parts[:-1], name) as parent:
        leaf = parts[-1]
        check_entry(entry_at(parent, leaf, name), "new", name)
        if isinstance(data, bytes):
            write_new_file(parent, leaf, data)
        else:
            os.mkdir(leaf, mode=0o755, dir_fd=parent)
            child = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY, dir_fd=parent)
            try:
                for filename, contents in data.items():
                    write_new_file(child, filename, contents)
            finally:
                os.close(child)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
            + "\n").encode()


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def json_object(data, location):
    try:
        result = json.loads(data, object_pairs_hook=unique_object,
                            parse_constant=lambda value: float(value))
        # Reject non-finite numbers throughout, including exponent overflow.
        json_bytes(result)
    except (ValueError, UnicodeError) as error:
        raise EngineError("input.json", location, str(error), "valid JSON without duplicate keys") from error
    require(isinstance(result, dict), "input.object", location, type(result).__name__, "object")
    return result


def field(record, key, location, expected_type):
    require(isinstance(record, dict), "input.object", location, type(record).__name__, "object")
    value = record.get(key)
    valid = isinstance(value, expected_type) and not (
        isinstance(value, bool) and expected_type is not bool)
    require(valid, f"input.{key}", location, value, str(expected_type),
            "FAIL" if key in record else "BLOCKED")
    return value


class Sources:
    """Snapshot exact bytes once so provenance describes the bytes actually rendered."""

    def __init__(self):
        self.data = {}

    def read(self, name):
        parts = components(name)
        canonical = "/".join(parts)
        if canonical not in self.data:
            self.data[canonical] = read_file(parts)
        return self.data[canonical]

    def json(self, name):
        return json_object(self.read(name), name)

    def hashes(self):
        return {name: digest(raw) for name, raw in sorted(self.data.items())}
