from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from gta6_prep import core
from gta6_prep.cli import main
from gta6_prep.core import (
    PrepError,
    assert_allowed_path,
    build_inventory,
    compare_inventories,
    create_evidence_zip,
    read_manifest,
    verify_inventory,
    write_json,
)


class EvidenceCoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "evidence"
        self.root.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def add(self, relative: str, data: bytes):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_cli(self, *args):
        stderr = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(stderr):
            status = main([str(arg) for arg in args])
        return status, stderr.getvalue()

    def test_inventory_and_verify(self):
        self.add("reconstructed/SARC0009/Save Game Data", b"ASAV-test")
        self.add("decrypted/SARC0009.jsav", b"JSAV-test")
        manifest = build_inventory(self.root, "xbox-test")
        self.assertEqual(manifest["fileCount"], 2)
        self.assertEqual(manifest["totalBytes"], 18)
        result = verify_inventory(manifest, self.root)
        self.assertTrue(result["ok"], result)

    def test_tampering_and_unlisted_files_are_detected(self):
        path = self.add("reconstructed/SARC0009/Save Game Data", b"original")
        manifest = build_inventory(self.root, "xbox-test")
        path.write_bytes(b"modified")
        self.add("extra.txt", b"extra")
        result = verify_inventory(manifest, self.root)
        self.assertFalse(result["ok"])
        reasons = {item["reason"] for item in result["failures"]}
        self.assertIn("content mismatch", reasons)
        self.assertIn("unlisted file", reasons)

    def test_forbidden_paths_are_rejected(self):
        for relative in (
            "victory-slots/SARC0009/v1000/0",
            "whiplash/save.bin",
            "session.json",
            "tokens/access.json",
            ".env",
            "game.exe",
            "script.rpf",
        ):
            with self.subTest(relative=relative):
                with self.assertRaises(PrepError):
                    assert_allowed_path(relative)

    def test_path_traversal_is_rejected(self):
        for relative in ("../secret", "/absolute", "C:/secret", "a\\b", "a//b"):
            with self.subTest(relative=relative):
                with self.assertRaises(PrepError):
                    assert_allowed_path(relative)

    def test_pack_contains_only_verified_manifest_files(self):
        self.add("reconstructed/SARC0009/Save Game Data", b"ASAV-test")
        self.add("metadata.json", b"{}")
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"
        result = create_evidence_zip(manifest, self.root, output)
        self.assertEqual(result["files"], 2)
        with zipfile.ZipFile(output) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), {
                "manifest.json",
                "metadata.json",
                "reconstructed/SARC0009/Save Game Data",
            })
            archived = json.loads(archive.read("manifest.json"))
            self.assertEqual(archived["fileCount"], 2)

    def test_pack_refuses_tampered_evidence(self):
        path = self.add("save.jsav", b"JSAV-test")
        manifest = build_inventory(self.root, "xbox-test")
        path.write_bytes(b"JSAV-changed")
        with self.assertRaises(PrepError):
            create_evidence_zip(manifest, self.root, Path(self.temp.name) / "bad.zip")

    def test_inventory_and_verify_refuse_outputs_in_the_evidence_directory(self):
        source = self.add("save.jsav", b"original")
        manifest = Path(self.temp.name) / "inventory.json"
        write_json(manifest, build_inventory(self.root, "xbox-test"))
        for command, arguments in (
            ("inventory", ("--label", "xbox-test")),
            ("verify", ("--manifest", manifest)),
        ):
            missing = self.root / "new-output.json"
            for output in (source, missing):
                with self.subTest(command=command, output=output.name):
                    status, stderr = self.run_cli(command, "--root", self.root, *arguments, "--output", output)
                    self.assertEqual(status, 2)
                    self.assertIn("outside the evidence directory", json.loads(stderr)["error"])
                    self.assertEqual(source.read_bytes(), b"original")
                    self.assertFalse(missing.exists())

    def test_cli_outputs_cannot_replace_their_input_json(self):
        self.add("save.jsav", b"original")
        metadata = Path(self.temp.name) / "metadata.json"
        manifest = Path(self.temp.name) / "inventory.json"
        write_json(metadata, {"notes": "keep this"})
        write_json(manifest, build_inventory(self.root, "xbox-test"))
        for source, args in (
            (metadata, ("inventory", "--root", self.root, "--label", "xbox-test", "--metadata", metadata)),
            (manifest, ("verify", "--root", self.root, "--manifest", manifest)),
            (manifest, ("compare", "--xbox", manifest, "--pc", manifest)),
        ):
            with self.subTest(command=args[0]):
                original = source.read_bytes()
                status, stderr = self.run_cli(*args, "--output", source)
                self.assertEqual(status, 2)
                self.assertIn("overwrite an input file", json.loads(stderr)["error"])
                self.assertEqual(source.read_bytes(), original)

    def test_pack_refuses_outputs_in_the_evidence_directory(self):
        self.add("save.jsav", b"original")
        manifest = build_inventory(self.root, "xbox-test")
        output = self.root / "evidence.zip"
        with self.assertRaisesRegex(PrepError, "outside the evidence directory"):
            create_evidence_zip(manifest, self.root, output)
        self.assertFalse(output.exists())

    def test_pack_checks_bytes_archived_after_source_verification(self):
        source = self.add("save.jsav", b"before")
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"

        def verify_then_change(*args, **kwargs):
            verification = verify_inventory(*args, **kwargs)
            source.write_bytes(b"update")
            return verification

        with patch.object(core, "verify_inventory", side_effect=verify_then_change):
            with self.assertRaisesRegex(PrepError, "Packed file does not match manifest"):
                create_evidence_zip(manifest, self.root, output)
        self.assertFalse(output.exists())

    def test_pack_rejects_root_manifest_name_collision(self):
        output = Path(self.temp.name) / "evidence.zip"
        for name in ("manifest.json", "MANIFEST.JSON"):
            with self.subTest(name=name):
                source = self.add(name, b"{}")
                manifest = build_inventory(self.root, "xbox-test")
                with self.assertRaisesRegex(PrepError, "reserved ZIP entry"):
                    create_evidence_zip(manifest, self.root, output)
                self.assertFalse(output.exists())
                source.unlink()

    def test_pack_accepts_nested_manifest_file(self):
        self.add("raw_atoms/manifest.json", b"{}")
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"
        create_evidence_zip(manifest, self.root, output)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), ["manifest.json", "raw_atoms/manifest.json"])
            self.assertEqual(archive.read("raw_atoms/manifest.json"), b"{}")

    def test_pack_supports_timestamps_older_than_zip_epoch(self):
        source = self.add("save.jsav", b"old export")
        os.utime(source, (0, 0))
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"
        create_evidence_zip(manifest, self.root, output)
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.getinfo("save.jsav").date_time[:3], (1980, 1, 1))
            self.assertEqual(archive.read("save.jsav"), b"old export")

    def test_pack_can_retry_after_a_failed_write(self):
        self.add("save.jsav", b"original")
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"
        with patch.object(zipfile.ZipFile, "write", side_effect=OSError("interrupted write")):
            with self.assertRaisesRegex(OSError, "interrupted write"):
                create_evidence_zip(manifest, self.root, output)
        self.assertFalse(output.exists())
        self.assertEqual(list(output.parent.glob(".gta6-prep-*")), [])
        result = create_evidence_zip(manifest, self.root, output)
        self.assertEqual(result["sha256"], core.sha256_file(output))

    def test_pack_does_not_replace_a_concurrently_created_output(self):
        self.add("save.jsav", b"original")
        manifest = build_inventory(self.root, "xbox-test")
        output = Path(self.temp.name) / "evidence.zip"
        verify_packed_files = core._verify_packed_files

        def verify_then_create_output(*args):
            verify_packed_files(*args)
            output.write_bytes(b"keep this")

        with patch.object(core, "_verify_packed_files", side_effect=verify_then_create_output):
            with self.assertRaises(FileExistsError):
                create_evidence_zip(manifest, self.root, output)
        self.assertEqual(output.read_bytes(), b"keep this")

    def test_manifest_round_trip_and_duplicate_rejection(self):
        self.add("save.jsav", b"JSAV-test")
        manifest = build_inventory(self.root, "xbox-test")
        path = Path(self.temp.name) / "manifest.json"
        write_json(path, manifest)
        self.assertEqual(read_manifest(path)["fileCount"], 1)
        manifest["files"].append(dict(manifest["files"][0]))
        write_json(path, manifest)
        with self.assertRaises(PrepError):
            read_manifest(path)

    def test_compare_inventories(self):
        self.add("same.txt", b"same")
        self.add("different.txt", b"xbox")
        self.add("xbox-only.txt", b"xbox")
        xbox = build_inventory(self.root, "xbox")
        (self.root / "xbox-only.txt").unlink()
        self.add("different.txt", b"pc")
        self.add("pc-only.txt", b"pc")
        pc = build_inventory(self.root, "pc")
        result = compare_inventories(xbox, pc)
        self.assertEqual(result["exactMatches"], ["same.txt"])
        self.assertEqual(result["differentContent"], ["different.txt"])
        self.assertEqual(result["xboxOnly"], ["xbox-only.txt"])
        self.assertEqual(result["pcOnly"], ["pc-only.txt"])


if __name__ == "__main__":
    unittest.main()
