"""Create a fresh upload ZIP from explicitly reviewed skill files."""

import argparse
import os
import re
import stat
from pathlib import Path
from unicodedata import normalize
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

MAX_FILES = 2_000
MAX_EXPANDED_BYTES = 128 * 1024 * 1024
WINDOWS_DEVICE = re.compile(r"(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])", re.I)


def is_link(info):
    attributes = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def reviewed_files(folder, names):
    root = folder.lstat()
    if is_link(root) or not stat.S_ISDIR(root.st_mode):
        raise ValueError("Choose a regular skill folder.")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", folder.name) or len(folder.name) > 64:
        raise ValueError("Name the skill folder with lowercase letters, digits and single hyphens.")
    if "SKILL.md" not in names or len(names) != len(set(names)):
        raise ValueError("List SKILL.md and each reviewed support file once.")

    if len(names) > MAX_FILES:
        raise ValueError("A skill ZIP can contain up to 2,000 files.")

    files = {}
    size = 0
    seen_prefixes = {}
    for name in names:
        parts = name.split("/")
        archive_name = f"{folder.name}/{name}"
        if len(parts) >= 32 or len(archive_name.encode("utf-8")) > 1024 or any(
            part in {"", ".", ".."}
            or part.endswith((" ", "."))
            or len(part.encode("utf-8")) > 255
            or any(char in '\\:<>"|?*' or ord(char) < 32 for char in part)
            or WINDOWS_DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
            or part.casefold() in {".git", ".ds_store", "__macosx"}
            for part in parts
        ):
            raise ValueError(f"Use a portable path inside the skill folder: {name!r}")

        source = folder
        key = ()
        for part in parts:
            source = source / part
            key += (normalize("NFC", part.casefold()),)
            if seen_prefixes.setdefault(key, source.as_posix()) != source.as_posix():
                raise ValueError(f"Conflicting file paths: {name!r}")
            info = source.lstat()
            if is_link(info):
                raise ValueError(f"Replace the link with a reviewed file before exporting: {name!r}")
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"Choose a regular file: {name!r}")
        size += info.st_size
        if size > MAX_EXPANDED_BYTES:
            raise ValueError("A skill ZIP can contain up to 128 MiB of files.")
        files[archive_name] = (source, info)
    return files


def fingerprint(info):
    return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns


def changed_file(name):
    return ValueError(f"The file changed while exporting: {name!r}. Review it and retry.")


def write_file(archive, name, source, expected):
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(source, flags), "rb") as stream:
        current = os.fstat(stream.fileno())
        if not stat.S_ISREG(current.st_mode) or fingerprint(current) != fingerprint(expected):
            raise changed_file(name)
        entry = ZipInfo(name)
        entry.create_system = 3
        entry.compress_type = ZIP_DEFLATED
        entry.external_attr = (stat.S_IFREG | (current.st_mode & 0o755)) << 16
        with archive.open(entry, "w") as member:
            remaining = expected.st_size
            while remaining:
                chunk = stream.read(min(remaining, 64 * 1024))
                if not chunk:
                    raise changed_file(name)
                member.write(chunk)
                remaining -= len(chunk)
        if fingerprint(os.fstat(stream.fileno())) != fingerprint(expected):
            raise changed_file(name)


def pack(folder, output, names):
    files = reviewed_files(folder, names)
    stream = output.open("xb")
    try:
        with stream, ZipFile(stream, "w") as archive:
            for name, (source, expected) in files.items():
                write_file(archive, name, source, expected)
    except BaseException:
        output.unlink()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("output", type=Path, help="New ZIP file")
    parser.add_argument("files", nargs="+", help="Reviewed paths inside the skill folder")
    args = parser.parse_args()
    try:
        pack(args.folder, args.output, args.files)
    except FileExistsError:
        parser.exit(1, "The ZIP already exists. Choose a new filename.\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
