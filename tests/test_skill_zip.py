import importlib.util
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_BZIP2, ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "skills/prompt-to-skill/scripts/pack_skill.py"
UNPACK = ROOT / "skills/skill-to-git/scripts/unpack_skill.py"
def load_helper(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


packer = load_helper("pack_skill", PACK)
unpacker = load_helper("unpack_skill", UNPACK)


class SkillZipTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "example"
        self.source.mkdir()
        (self.source / "SKILL.md").write_text("Sample skill", encoding="utf-8")
        self.archive = self.root / "example.zip"
        self.output = self.root / "unpacked"

    def command(self, script, *args):
        return subprocess.run(
            [sys.executable, script, *args], capture_output=True, text=True
        )

    def write_zip(self, extra=(), compression=ZIP_DEFLATED):
        with ZipFile(self.archive, "w", compression=compression) as archive:
            archive.writestr("SKILL.md", "Sample skill")
            for name, text in extra:
                archive.writestr(name, text)

    def assert_clean_failure(self, result, message):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.output.exists())

    def test_export_and_import_reviewed_files(self):
        (self.source / "private.txt").write_text("Unselected synthetic data", encoding="utf-8")
        script = self.source / "script.sh"
        script.write_text("#!/bin/sh\n", encoding="utf-8")
        script.chmod(0o700)
        args = (self.source, self.archive, "SKILL.md", "script.sh")
        self.command(PACK, *args).check_returncode()
        with ZipFile(self.archive) as archive:
            self.assertEqual(set(archive.namelist()), {"example/SKILL.md", "example/script.sh"})
        before = self.archive.read_bytes()
        script.unlink()
        self.assertIn("already exists", self.command(PACK, self.source, self.archive, "SKILL.md").stderr)
        self.assertEqual(self.archive.read_bytes(), before)
        self.command(UNPACK, self.archive, self.output).check_returncode()
        self.assertEqual((self.output / "SKILL.md").read_text(encoding="utf-8"), "Sample skill")
        if sys.platform != "win32":
            self.assertTrue((self.output / "script.sh").stat().st_mode & stat.S_IXUSR)
        self.assertIn("already exists", self.command(UNPACK, self.archive, self.output).stderr)
        self.assertTrue((self.output / "SKILL.md").exists())

    def test_export_rejects_a_link_in_the_reviewed_path(self):
        external = self.root / "external"
        external.mkdir()
        (external / "reference.md").write_text("Synthetic neighbor", encoding="utf-8")
        try:
            (self.source / "references").symlink_to(external, target_is_directory=True)
        except (NotImplementedError, OSError):
            self.skipTest("Symlinks are unavailable")
        result = self.command(PACK, self.source, self.archive, "SKILL.md", "references/reference.md")
        self.assert_clean_failure(result, "Replace the link")
        self.assertFalse(self.archive.exists())

    def test_export_discards_output_if_a_reviewed_file_changes(self):
        names = ["SKILL.md"]
        reviewed = packer.reviewed_files(self.source, names)
        (self.source / "SKILL.md").write_text("Changed after review", encoding="utf-8")
        with patch.object(packer, "reviewed_files", return_value=reviewed):
            with self.assertRaisesRegex(ValueError, "changed while exporting"):
                packer.pack(self.source, self.archive, names)
        self.assertFalse(self.archive.exists())

    def test_flat_archive_and_finder_metadata(self):
        self.write_zip([("__MACOSX/._SKILL.md", "Finder metadata"), ("references/help.md", "help")])
        with ZipFile(self.archive, "a") as archive:
            archive.comment = b"Reviewed skill export"
        self.command(UNPACK, self.archive, self.output).check_returncode()
        self.assertEqual((self.output / "references/help.md").read_text(encoding="utf-8"), "help")
        self.assertFalse((self.output / "__MACOSX").exists())

    def test_colliding_archive_paths_are_rejected_before_writes(self):
        cases = (
            [("References/one.txt", "1"), ("references/two.txt", "2")],
            [("café/one.txt", "1"), ("cafe\N{COMBINING ACUTE ACCENT}/two.txt", "2")],
            [("references", "1"), ("references/two.txt", "2")],
        )
        for entries in cases:
            with self.subTest(entries=entries):
                self.write_zip(entries)
                self.assert_clean_failure(self.command(UNPACK, self.archive, self.output), "Conflicting")

    def test_invalid_paths_and_archive_types_are_rejected(self):
        link = ZipInfo("linked")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o700) << 16
        for name, message in (
            ("../elsewhere", "Unsafe"),
            (".git/config", "embedded Git metadata"),
            ("nested/SKILL.md", "exactly one"),
            (link, "Unsupported ZIP entry"),
        ):
            with self.subTest(name=name):
                self.write_zip([(name, "Synthetic content")])
                self.assert_clean_failure(self.command(UNPACK, self.archive, self.output), message)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            self.write_zip([("SKILL.md", "Duplicate")])
        self.assert_clean_failure(self.command(UNPACK, self.archive, self.output), "Duplicate archive path")
        self.write_zip(compression=ZIP_BZIP2)
        self.assert_clean_failure(self.command(UNPACK, self.archive, self.output), "Unsupported ZIP entry")

    def test_limits_are_checked_before_zip_open(self):
        self.write_zip()
        for limit in ("MAX_ARCHIVE_BYTES", "MAX_DIRECTORY_BYTES"):
            with self.subTest(limit=limit), patch.object(unpacker, limit, 1):
                with patch.object(unpacker, "ZipFile") as zip_file:
                    with self.assertRaisesRegex(ValueError, "exceeds|too much"):
                        unpacker.unpack(self.archive, self.output)
                    zip_file.assert_not_called()
                    self.assertFalse(self.output.exists())

    def test_damaged_entry_has_a_plain_error_and_cleans_up(self):
        self.write_zip([("references/help.md", "Example reference")])
        data = bytearray(self.archive.read_bytes())
        with ZipFile(self.archive) as archive:
            entry = archive.getinfo("references/help.md")
        name_length, extra_length = struct.unpack_from("<HH", data, entry.header_offset + 26)
        data[entry.header_offset + 30 + name_length + extra_length] = 0xFF
        self.archive.write_bytes(data)
        self.assert_clean_failure(self.command(UNPACK, self.archive, self.output), "Export the skill again")


if __name__ == "__main__":
    unittest.main()
