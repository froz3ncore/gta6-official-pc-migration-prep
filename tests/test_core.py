from __future__ import annotations

import json
import tempfile
import unittest
import zipfile
from pathlib import Path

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
