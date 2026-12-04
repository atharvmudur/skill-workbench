"""Extract a single Agent Skill ZIP into a new directory."""

import argparse
import os
import re
import shutil
import stat
import struct
import zlib
from pathlib import Path, PurePosixPath
from unicodedata import normalize
from zipfile import BadZipFile, ZIP_DEFLATED, ZIP_STORED, ZipFile

MAX_ENTRIES = 2_000
MAX_ARCHIVE_BYTES = 160 * 1024 * 1024
MAX_EXPANDED_BYTES = 128 * 1024 * 1024
MAX_DIRECTORY_BYTES = 4 * 1024 * 1024
ZIP_END = struct.Struct("<4s4H2IH")
ZIP_END_MAGIC = b"PK\x05\x06"
ZIP64_LOCATOR_MAGIC = b"PK\x06\x07"
ZIP64_LOCATOR_BYTES = 20
WINDOWS_DEVICE = re.compile(r"(CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])", re.I)


def member_path(member):
    name = member.orig_filename.removesuffix("/")
    parts = name.split("/")
    if len(parts) > 32 or len(name.encode("utf-8")) > 1024 or any(
        part in {"", ".", ".."}
        or part.endswith((" ", "."))
        or len(part.encode("utf-8")) > 255
        or any(char in '\\:<>"|?*' or ord(char) < 32 for char in part)
        or WINDOWS_DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
        for part in parts
    ):
        raise ValueError(f"Unsafe archive path: {member.orig_filename!r}")

    kind = stat.S_IFMT(member.external_attr >> 16)
    expected_kind = stat.S_IFDIR if member.is_dir() else stat.S_IFREG
    if (
        kind not in {0, expected_kind}
        or member.flag_bits & 1
        or member.compress_type not in {ZIP_STORED, ZIP_DEFLATED}
    ):
        raise ValueError(f"Unsupported ZIP entry: {member.orig_filename!r}. Use a standard ZIP of regular files.")
    if any(part.casefold() == ".git" for part in parts):
        raise ValueError("The ZIP contains embedded Git metadata.")
    return PurePosixPath(*parts)


def check_path_collision(path, is_dir, seen):
    key = tuple(normalize("NFC", part.casefold()) for part in path.parts)
    for size in range(1, len(key) + 1):
        prefix = PurePosixPath(*path.parts[:size])
        entry = (prefix, size < len(key) or is_dir)
        other = seen.setdefault(key[:size], entry)
        if other != entry:
            raise ValueError(f"Conflicting archive paths: {other[0].as_posix()!r} and {prefix.as_posix()!r}")


def extraction_plan(archive):
    members = archive.infolist()
    if len(members) > MAX_ENTRIES or sum(m.file_size for m in members) > MAX_EXPANDED_BYTES:
        raise ValueError("The ZIP exceeds 2,000 entries or 128 MiB expanded.")

    files = {}
    seen = {}
    for member in members:
        path = member_path(member)
        if path.parts[0] == "__MACOSX" or path.name == ".DS_Store":
            continue
        check_path_collision(path, member.is_dir(), seen)
        if member.is_dir():
            continue
        if path in files:
            raise ValueError(f"Duplicate archive path: {path.as_posix()!r}")
        files[path] = member

    skill_files = [path for path in files if path.name == "SKILL.md"]
    if len(skill_files) != 1:
        raise ValueError("The ZIP must contain exactly one SKILL.md.")
    root = skill_files[0].parent
    if len(root.parts) > 1 or any(not path.is_relative_to(root) for path in files):
        raise ValueError("Use a ZIP of one skill folder or its contents.")
    return {path.relative_to(root): member for path, member in files.items()}


def check_archive_size(stream):
    size = os.fstat(stream.fileno()).st_size
    if size > MAX_ARCHIVE_BYTES:
        raise ValueError("The ZIP file exceeds 160 MiB.")

    # zipfile loads the central directory on open. Bound its size first.
    # The end record can follow a directory with a comment of up to 65,535 bytes.
    tail_start = max(0, size - ZIP_END.size - 65_535)
    stream.seek(tail_start)
    tail = stream.read(size - tail_start)
    end = tail.rfind(ZIP_END_MAGIC)
    if end < 0 or len(tail) - end < ZIP_END.size:
        raise BadZipFile("Missing ZIP end record.")
    _, disk, directory_disk, entries_here, entries, length, offset, comment = ZIP_END.unpack_from(tail, end)
    end_offset = tail_start + end
    if any((disk, directory_disk)) or entries_here != entries:
        raise ValueError("Use a single-file ZIP.")
    if entries > MAX_ENTRIES or length > MAX_DIRECTORY_BYTES:
        raise ValueError("The ZIP contains too many entries or too much directory metadata.")
    if offset + length != end_offset or end + ZIP_END.size + comment != len(tail):
        raise BadZipFile("Unreadable ZIP directory.")
    if end_offset >= ZIP64_LOCATOR_BYTES:
        stream.seek(end_offset - ZIP64_LOCATOR_BYTES)
        if stream.read(4) == ZIP64_LOCATOR_MAGIC:
            raise ValueError("Export the skill as a standard ZIP, without a ZIP64 directory.")
    stream.seek(0)


def unpack(archive_path, output):
    if not archive_path.is_file():
        raise ValueError("Choose a ZIP file from your device.")
    with archive_path.open("rb") as stream:
        check_archive_size(stream)
        with ZipFile(stream) as archive:
            files = extraction_plan(archive)
            output.mkdir()
            try:
                for path, member in files.items():
                    target = output.joinpath(*path.parts)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(member) as source, target.open("xb") as destination:
                        shutil.copyfileobj(source, destination)
                    if (member.external_attr >> 16) & stat.S_IXUSR:
                        target.chmod(target.stat().st_mode | stat.S_IXUSR)
            except BaseException:
                shutil.rmtree(output)
                raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path, help="New directory named after the skill")
    args = parser.parse_args()
    try:
        unpack(args.archive, args.output)
    except (BadZipFile, EOFError, zlib.error):
        parser.exit(1, "The ZIP is unreadable or damaged. Export the skill again and retry.\n")
    except FileExistsError:
        parser.exit(1, "The output directory already exists. Choose a new directory.\n")
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
