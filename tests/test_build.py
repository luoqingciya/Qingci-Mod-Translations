# Copyright (C) 2026 luoqingci
# SPDX-License-Identifier: GPL-3.0-only
# 附加条款（第 7 条）：见 ADDITIONAL-TERMS.md

import hashlib
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import build


class BundleTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "data"
        self.output = Path(tmp.name) / "dist"
        shutil.copytree(build.ROOT / "data", self.source)

    def make(self, version="2026.12.27.1"):
        build.build(version, self.source, self.output)

    def test_manifest_matches_all_source_tables_and_exact_bytes(self):
        self.make()
        manifest = json.loads((self.output / "manifest.json").read_bytes())
        raw = (self.output / "translations.json").read_bytes()
        package = json.loads(raw)
        self.assertEqual(manifest, {
            "schema": 1, "version": "2026.12.27.1",
            "size": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        })
        self.assertEqual(package["schema"], 1)
        self.assertEqual(package["version"], manifest["version"])
        for kind, filename in build.SOURCES.items():
            self.assertEqual(package[kind], json.loads((self.source / filename).read_bytes()))
        self.make()
        self.assertEqual(raw, (self.output / "translations.json").read_bytes())

    def test_invalid_inputs_do_not_build_partial_release(self):
        for raw in ['[]', '{}', 'bad', '{"a":""}', '{" a":"x"}', '{"a":1}',
                    '{"a":"x","a":"y"}', '{"a":"x","\\u0061":"z"}',
                    '{"a":"x\\ny"}', '{"../x":"x"}', '{"a":null}']:
            with self.subTest(raw=raw):
                (self.source / "mod-zh.json").write_text(raw, encoding="utf-8")
                with self.assertRaises(ValueError):
                    self.make()
                self.assertFalse(self.output.exists())

    def test_exact_category_ids(self):
        path = self.source / "mod-categories-zh.json"
        categories = json.loads(path.read_bytes())
        categories["unexpected"] = categories.pop("magic")
        path.write_bytes(build.encode(categories))
        with self.assertRaises(ValueError):
            self.make()

    def test_versions(self):
        for v in ["2026.02.29.1", "2026.01.01.0", "2026.01.01.01", "../v1",
                  "2026.12.27.18446744073709551616"]:
            with self.subTest(version=v), self.assertRaises(ValueError):
                self.make(v)

    def test_oversize_package(self):
        with patch.object(build, "MAX_BYTES", 15), self.assertRaises(ValueError):
            self.make()
