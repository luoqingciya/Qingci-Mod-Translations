# Copyright (C) 2026 luoqingci
# SPDX-License-Identifier: GPL-3.0-only
# 附加条款（第 7 条）：见 ADDITIONAL-TERMS.md

"""Validate the three source tables and build one reproducible QCL release."""

import argparse
import hashlib
import json
import re
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "names": "mod-zh.json",
    "aliases": "mod-search-aliases.json",
    "categories": "mod-categories-zh.json",
}
CATEGORY_IDS = frozenset("""
    adventure cursed decoration economy equipment food game-mechanics library magic
    management minigame mobs optimization social storage technology transportation
    utility worldgen
""".split())
MAX_BYTES = 16 * 1024 * 1024


def unique(pairs):
    data = {}
    for key, value in pairs:
        if key in data:
            raise ValueError(f"duplicate key {key!r}")
        data[key] = value
    return data


def load_table(path, kind):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"expected a regular file at {path}")
    table = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(table, dict) or not table:
        raise ValueError(f"{path.name} must be a non-empty object")
    for key, value in table.items():
        for text in (key, value):
            if (not isinstance(text, str) or not text or text.strip() != text or
                    any(unicodedata.category(ch) in {"Cc", "Cs", "Cf"} for ch in text)):
                raise ValueError(f"invalid entry for {key!r} in {path.name}")
        if kind == "names" and not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            raise ValueError(f"invalid Modrinth slug {key!r}")
    if kind == "categories" and set(table) != CATEGORY_IDS:
        raise ValueError(f"unexpected or missing category IDs {sorted(set(table) ^ CATEGORY_IDS)}")
    return table


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def build(version, source=ROOT / "data", output=ROOT / "dist"):
    if not re.fullmatch(r"[0-9]{4}\.[0-9]{2}\.[0-9]{2}\.[1-9][0-9]*", version):
        raise ValueError("expected YYYY.MM.DD.N")
    date.fromisoformat(version[:10].replace(".", "-"))
    if int(version[11:]) >= 2**64:
        raise ValueError("release number exceeds u64")
    tables = {key: load_table(source / file, key) for key, file in SOURCES.items()}
    common = {"schema": 1, "version": version}
    data = encode({**common, **tables})
    if len(data) > MAX_BYTES:
        raise ValueError("bundle exceeds 16 MiB")
    digest = hashlib.sha256(data).hexdigest()
    manifest = encode({**common, "size": len(data), "sha256": digest})
    output.mkdir(exist_ok=True, parents=True)
    (output / "translations.json").write_bytes(data)
    (output / "manifest.json").write_bytes(manifest)
    counts = {key: len(table) for key, table in tables.items()}
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", help="YYYY.MM.DD.N")
    args = parser.parse_args()
    counts = build(args.version)
    print(f"{counts['names']} 条模组译名，{counts['aliases']} 条搜索别名，"
          f"{counts['categories']} 个分类。")
