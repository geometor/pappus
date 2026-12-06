"""Source-first assembly, 624-folio audit, and cold-rebuild byte parity tests for Pappus's *Synagoge*."""

from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path

from geometor.pappus.assemble import (
    BOOK_DOCSRC,
    EDITIONS,
    assemble_all,
    assemble_book,
    assemble_edition,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
RES_DIR = REPO_ROOT / "resources"
DOC_BOOK = REPO_ROOT / "docsrc" / BOOK_DOCSRC


def _assembled_tree_bytes(book_root: Path) -> dict[str, bytes]:
    """Collect byte contents of every file owned by ``geometor.pappus.assemble``."""
    files: dict[str, bytes] = {}
    for top_name in ("index.rst", "title-el.rst", "summary.rst"):
        p = book_root / top_name
        if p.is_file():
            files[top_name] = p.read_bytes()
    for bk_dir in sorted(book_root.glob("book_*")):
        if not bk_dir.is_dir():
            continue
        for p in sorted(bk_dir.rglob("*")):
            if p.is_file():
                files[p.relative_to(book_root).as_posix()] = p.read_bytes()
    return files


def _copy_or_link_scan(src: str, dst: str) -> str:
    """Symlink large archival scan PNGs in ``tmp_path`` while copying all text/JSON/SVG assets."""
    if src.endswith(".png"):
        os.symlink(src, dst)
        return dst
    return shutil.copy2(src, dst)


def test_all_three_editions_folio_layer_completeness() -> None:
    """All 624 archival scans across Hultsch Vols. I–III have full manifests, notes, and 27 diagrams."""
    expected_counts = {
        "hultsch_1876_vol1": (132, 46, 0),
        "hultsch_1877_vol2": (47, 12, 0),
        "synagoge": (445, 62, 27),
    }

    total_scans = 0
    total_graphics = 0

    for ed_slug, (exp_scans, exp_content, exp_gfx) in expected_counts.items():
        ed_dir = RES_DIR / ed_slug
        folios_dir = ed_dir / "folios"

        # Legacy OCR / raw graphic extraction directories must not exist
        assert not (ed_dir / "extracted_text").exists()
        assert not (ed_dir / "extracted_graphics").exists()

        smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
        fmap = json.loads((ed_dir / "folio_map.json").read_text(encoding="utf-8"))

        disk_scans = sorted(p.stem for p in folios_dir.glob("[0-9][0-9][0-9][0-9].png"))
        assert len(disk_scans) == exp_scans
        assert set(smap["folios"].keys()) == set(disk_scans)
        for fid in disk_scans:
            assert fid in fmap and f"{ed_slug}:{fid}" in fmap
            assert (folios_dir / f"{fid}.notes.rst").is_file(), f"Missing {ed_slug}/{fid}.notes.rst"
            jpath = folios_dir / f"{fid}.json"
            assert jpath.is_file(), f"Missing {ed_slug}/{fid}.json"
            jdata = json.loads(jpath.read_text(encoding="utf-8"))
            assert jdata["folio"] == fid
            for gfx in jdata.get("graphics", []):
                assert len(gfx["bbox"]) == 4
                assert all(isinstance(v, int) and v >= 0 for v in gfx["bbox"])
                assert (folios_dir / gfx["file"]).is_file()
                assert (folios_dir / gfx["svg_file"]).is_file()
                assert gfx["publish_png"] is False
                total_graphics += 1

        content_count = sum(
            1
            for info in smap["folios"].values()
            if info.get("kind") not in {"blank", "archive_boilerplate", "bound_with"}
        )
        assert content_count == exp_content
        total_scans += len(disk_scans)

    assert total_scans == 624
    assert total_graphics == 27


def test_assemble_check_clean_healed_greek_and_zero_inline_folios() -> None:
    """Running ``assemble_all`` in check mode reports zero diffs, ``audit_ok=True``, and healed Greek."""
    assert assemble_book is assemble_edition

    res = assemble_all(REPO_ROOT, check=True)
    assert res["ok"] is True
    assert len(res["editions"]) == len(EDITIONS) == 3

    total_units = 0
    total_collections = 0
    for ed_res in res["editions"]:
        assert ed_res["ok"] is True
        assert ed_res["audit_ok"] is True
        assert ed_res["diffs"] == []
        audit = ed_res["audit"]
        assert audit["unmapped_scans"] == []
        assert audit["missing_rst"] == []
        assert audit["stub_rst"] == []
        assert audit["missing_notes"] == []
        assert audit["missing_crops"] == []
        assert audit["missing_svgs"] == []
        total_units += ed_res["units_count"]
        total_collections += ed_res["collections_count"]

    assert total_units == 35
    assert total_collections == 6

    # Verify healed Greek hyphenated words across folio turns
    prop15_el = (
        DOC_BOOK / "book_04" / "prop_14_18_arbelos" / "prop_15_radical_chord" / "el.rst"
    ).read_text(encoding="utf-8")
    assert "ἐκβληθεῖσαν" in prop15_el

    prop18_el = (
        DOC_BOOK / "book_04" / "prop_14_18_arbelos" / "prop_18_infinite_circle_chain" / "el.rst"
    ).read_text(encoding="utf-8")
    assert "κάθετοι" in prop18_el
    assert "διαμέτρῳ" in prop18_el

    # Verify root summary, zero inline .. folio::, explicit <edition>:<NNNN> :folios:, and provenance colophons
    assert (DOC_BOOK / "summary.rst").is_file()
    for rel_path, raw_bytes in _assembled_tree_bytes(DOC_BOOK).items():
        if not rel_path.endswith(".rst"):
            continue
        txt = raw_bytes.decode("utf-8")
        assert not re.search(r"^\s*\.\.\s+folio::", txt, flags=re.MULTILINE), (
            f"Unexpected inline .. folio:: directive in {rel_path}"
        )
        assert ":folios:" in txt, f"Missing :folios: frontmatter in {rel_path}"
        if rel_path.count("/") >= 2 and rel_path.endswith("/notes.rst"):
            assert ".. container:: provenance-colophon" in txt


def test_cold_rebuild_byte_for_byte_parity(tmp_path: Path) -> None:
    """Cold-assembling all 3 editions into an empty ``tmp_path`` yields byte-for-byte parity."""
    for ed_slug in sorted(EDITIONS):
        src_ed = RES_DIR / ed_slug
        dst_ed = tmp_path / "resources" / ed_slug
        shutil.copytree(src_ed, dst_ed, copy_function=_copy_or_link_scan)
    (tmp_path / "docsrc").mkdir(parents=True, exist_ok=True)

    res = assemble_all(tmp_path, write=True)
    assert res["ok"] is True
    assert all(ed["audit_ok"] for ed in res["editions"])

    chk = assemble_all(tmp_path, check=True)
    assert chk["ok"] is True
    assert all(ed["diffs"] == [] for ed in chk["editions"])

    expected = _assembled_tree_bytes(DOC_BOOK)
    actual = _assembled_tree_bytes(tmp_path / "docsrc" / BOOK_DOCSRC)
    assert len(expected) == 185
    assert set(actual.keys()) == set(expected.keys()), (
        f"File tree mismatch: extra={sorted(set(actual) - set(expected))}, "
        f"missing={sorted(set(expected) - set(actual))}"
    )
    for rel_path, exp_bytes in expected.items():
        assert actual[rel_path] == exp_bytes, f"Byte mismatch on cold rebuild: {rel_path}"
