"""Deterministic source-first Book Codex assembler for Pappus's *Synagoge*.

Compiles 100% of the multi-track *Mathematical Collection* (*Synagoge*, Books III,
IV, V, VII & VIII) under ``docsrc/synagoge/`` directly from the three archival
Hultsch critical-edition witness directories under ``resources/``:

1. ``resources/hultsch_1876_vol1/`` (132 scans, 46 Greek body folios) — Books III,
   IV, and V (3 book containers and 20 atomic units).
2. ``resources/hultsch_1877_vol2/`` (47 scans, 12 Greek body folios) — Book VII,
   *The Treasury of Analysis* (1 book container and 7 atomic units).
3. ``resources/synagoge/`` (445 scans, 38 Greek body folios + 7 frontmatter folios +
   17 diagram plate folios, 27 calibrated ``.euclid-graphic`` SVGs) — Book Root
   (``index.rst``, ``title-el.rst``, ``summary.rst``) and Book VIII, *Architectonic
   Mechanics* (1 book container and 8 atomic units).

Usage::

    python -m geometor.pappus.assemble --check
    python -m geometor.pappus.assemble
    python -m geometor.pappus.assemble --edition hultsch_1876_vol1
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        parse_folio_rst,
        render_provenance_colophon,
        sync_collection_containers,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        parse_folio_rst,
        render_provenance_colophon,
        sync_collection_containers,
    )

GH_ORG = "geometor"
GH_REPO = "pappus"
GH_BRANCH = "main"
BOOK_DOCSRC = "synagoge"
UNIT_TRACKS = "English: index | Greek: el | Summary: summary | Notes: notes"
ROOT_TRACKS = "English: index | Greek: title-el | Summary: summary"

_FOLIO_META_LINE_RE = re.compile(
    r"^:(?:folio|page|section|language|book|title|unit|kind|status|signature):(?:\s|$)"
)
_SOURCE_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_DIRECTIVE_START_RE = re.compile(r"^\.\.\s+[a-zA-Z0-9_-]+::")
_UNIT_BREAK_RE = re.compile(r"^\.\.\s+unit-break::\s+(\S+)\s*$")
_INLINE_FOLIO_DIRECTIVE_RE = re.compile(r"^\.\.\s+folio::\b")
_ANCHOR_LINE_RE = re.compile(r"^\.\.\s+_([^:]+):\s*$")
_HEADING_UNDERLINE_RE = re.compile(r"^[=\-~^\"+#*`]{3,}$")
_TRANSITION_RE = re.compile(r"^-{4,}$")
_SUPERSEDED_PNG_PIC_RE = re.compile(r"^\.\.\s+(?:picture|image|figure)::\s*(\d{4}\.g\d+\.png)\s*$")
_LOCAL_SVG_PIC_RE = re.compile(r"^\.\.\s+(?:picture|image|figure)::\s*(\d{4}\.g\d+\.svg)\s*$")
_HYPHEN_END_RE = re.compile(r"([A-Za-z\u00C0-\u024F\u0370-\u03FF\u1F00-\u1FFF])-\s*$")
_TERMINAL_PUNCT_RE = re.compile(r"[.?!:;\u037E\u00B7]$")
_TRAILING_CLOSERS_RE = re.compile(r"(\*|\)|\]|»|\"|\u201D)+\s*$")
_LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
_CHAPTER_START_RE = re.compile(r"^\*\*\d+\.")


@dataclass(frozen=True)
class EditionConfig:
    """Declarative assembly metadata for one Hultsch *Synagoge* witness volume."""

    edition_slug: str
    volume_label: str
    book_docsrc: str = BOOK_DOCSRC
    owns_root: bool = False


EDITIONS: dict[str, EditionConfig] = {
    "hultsch_1876_vol1": EditionConfig(
        edition_slug="hultsch_1876_vol1",
        volume_label="Hultsch Vol. I (1876 · Books III–V)",
        owns_root=False,
    ),
    "hultsch_1877_vol2": EditionConfig(
        edition_slug="hultsch_1877_vol2",
        volume_label="Hultsch Vol. II (1877 · Book VII)",
        owns_root=False,
    ),
    "synagoge": EditionConfig(
        edition_slug="synagoge",
        volume_label="Hultsch Vol. III (1878 · Book VIII & Appendix Plates)",
        owns_root=True,
    ),
}

__all__ = [
    "BOOK_DOCSRC",
    "EDITIONS",
    "EditionConfig",
    "assemble_all",
    "assemble_book",
    "assemble_edition",
    "compile_unit_greek_body",
    "default_repo_root",
    "main",
    "slice_folio_for_unit",
]


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/pappus`` repository."""
    return Path(__file__).resolve().parents[3]


def _write_if_changed(path: Path, content: str, *, write: bool) -> bool:
    """Write UTF-8 text ``content`` to ``path`` if it differs from disk."""
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    changed = existing != content
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return changed


def _write_bytes_if_changed(path: Path, data: bytes, *, write: bool) -> bool:
    """Write binary ``data`` to ``path`` if it differs from disk."""
    existing = path.read_bytes() if path.is_file() else None
    changed = existing != data
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return changed


def _rst_heading(title: str, char: str) -> str:
    """Format a single-line RST heading underlined with ``char``."""
    clean = " ".join(title.splitlines()).strip()
    return f"{clean}\n{char * max(len(clean), 3)}"


def _format_frontmatter(fields: list[tuple[str, str]]) -> str:
    """Format ordered ``(key, value)`` frontmatter lines omitting empty values."""
    return "\n".join(f":{k}: {v}" for k, v in fields if v)


def _split_source_meta_and_body(text: str) -> tuple[dict[str, str], str]:
    """Split leading RST frontmatter field lines from body text."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        m = _SOURCE_META_LINE_RE.match(s)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def _extract_leading_anchors(body: str) -> tuple[list[str], str]:
    """Extract leading ``.. _anchor:`` lines from ``body``."""
    lines = body.splitlines()
    anchors: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        m = _ANCHOR_LINE_RE.match(s)
        if m:
            anchors.append(m.group(1).strip())
            i += 1
            continue
        break
    return anchors, "\n".join(lines[i:]).strip()


def _dedupe_anchors(anchors: list[str]) -> list[str]:
    """Deduplicate Sphinx anchor targets case-insensitively while preserving order."""
    out: list[str] = []
    seen: set[str] = set()
    for anc in anchors:
        clean = anc.strip().lstrip("_").rstrip(":")
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def _strip_inline_folio_directives(body: str) -> str:
    """Remove any stray inline ``.. folio::`` directive blocks from source prose."""
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if _INLINE_FOLIO_DIRECTIVE_RE.match(lines[i].strip()):
            i += 1
            while i < n:
                nxt = lines[i]
                if not nxt.strip():
                    i += 1
                    break
                if nxt.startswith((" ", "\t")):
                    i += 1
                    continue
                break
            continue
        out.append(lines[i])
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _body_starts_with_h1(body: str) -> bool:
    """Return True if ``body`` begins with an ``===`` top-level RST heading."""
    lines = body.splitlines()
    if len(lines) >= 2 and lines[0].strip() and re.fullmatch(r"={3,}", lines[1].strip()):
        return True
    return bool(
        len(lines) >= 3
        and re.fullmatch(r"={3,}", lines[0].strip())
        and lines[1].strip()
        and re.fullmatch(r"={3,}", lines[2].strip())
    )


def _clean_folio_lines(text: str) -> tuple[dict[str, str], list[str]]:
    """Parse leading folio field lines and return ``(meta, body_lines)``."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        if _FOLIO_META_LINE_RE.match(s):
            key, val = s[1:].split(":", 1)
            meta[key.strip()] = val.strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, lines[i:]


def slice_folio_for_unit(
    folio_text: str,
    target_unit_id: str,
    *,
    book_docsrc: str = BOOK_DOCSRC,
) -> list[str]:
    """Extract the exact RST lines belonging to ``target_unit_id`` from a folio file.

    Shared boundary folios declare ``.. unit-break:: <book>/<slug>`` between units;
    lines before the first ``.. unit-break::`` belong to the folio's ``:unit:`` header.

    Args:
        folio_text: Raw contents of ``folios/<NNNN>.rst``.
        target_unit_id: Canonical unit identifier (e.g. ``synagoge/book_03/preface``).
        book_docsrc: Book docsrc directory name used to qualify bare ``:unit:`` slugs.

    Returns:
        List of RST lines belonging to ``target_unit_id``.
    """
    meta, body_lines = _clean_folio_lines(folio_text)
    raw_unit = meta.get("unit", "").strip()
    current_uid = (
        raw_unit if "/" in raw_unit or not raw_unit else f"{book_docsrc}/{raw_unit}"
    )

    segments: list[tuple[str, list[str]]] = [(current_uid, [])]
    for ln in body_lines:
        m = _UNIT_BREAK_RE.match(ln.strip())
        if m:
            next_uid = m.group(1).strip()
            if "/" not in next_uid:
                next_uid = f"{book_docsrc}/{next_uid}"
            segments.append((next_uid, []))
            continue
        segments[-1][1].append(ln)

    collected: list[str] = []
    for uid, seg_lines in segments:
        if uid == target_unit_id:
            if collected:
                collected.append("")
            collected.extend(seg_lines)
    return collected


def _split_rst_blocks(lines: list[str]) -> list[str]:
    """Split RST lines into indentation-aware blocks preserving multi-line directives."""
    blocks: list[str] = []
    n = len(lines)
    i = 0
    while i < n:
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        if _DIRECTIVE_START_RE.match(lines[i]):
            start = i
            i += 1
            while i < n:
                if lines[i].strip() and not lines[i].startswith((" ", "\t")):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
        else:
            start = i
            i += 1
            while i < n and lines[i].strip():
                if _DIRECTIVE_START_RE.match(lines[i]):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
    return blocks


def _is_heading_block(block: str) -> bool:
    """Return True if ``block`` is a 2-line or overlined 3-line RST heading."""
    ls = [ln.rstrip() for ln in block.strip().splitlines() if ln.strip()]
    if len(ls) == 2 and _HEADING_UNDERLINE_RE.match(ls[1].strip()):
        return True
    return bool(
        len(ls) == 3
        and _HEADING_UNDERLINE_RE.match(ls[0].strip())
        and _HEADING_UNDERLINE_RE.match(ls[2].strip())
    )


def _is_structural_block(block: str) -> bool:
    """Return True if ``block`` is a heading, directive, table, transition, or list item."""
    s = block.strip()
    if not s or _is_heading_block(s):
        return True
    if _TRANSITION_RE.match(s) or s == "* * *":
        return True
    first = s.splitlines()[0].lstrip()
    if _DIRECTIVE_START_RE.match(first) or first.startswith(("| ", "+-", ".. _", ".. [")):
        return True
    return bool(_LIST_ITEM_RE.match(first))


def _is_picture_block(block: str) -> bool:
    """Return True if ``block`` is a ``.. picture::`` / ``image::`` / ``figure::`` directive."""
    first = block.strip().splitlines()[0].strip() if block.strip() else ""
    return bool(re.match(r"^\.\.\s+(?:picture|image|figure)::\s+\S+", first))


def _needs_prose_continuation(prev: str, nxt: str) -> bool:
    """Return True if ``prev`` continues directly into ``nxt`` across a folio boundary."""
    if _is_structural_block(prev) or _is_structural_block(nxt):
        return False
    if _HYPHEN_END_RE.search(prev):
        return True
    if _CHAPTER_START_RE.match(nxt.strip()):
        return False
    tail = _TRAILING_CLOSERS_RE.sub("", prev.strip())
    return bool(tail and not _TERMINAL_PUNCT_RE.search(tail))


def _join_prose(prev: str, nxt: str) -> str:
    """Join ``prev`` and ``nxt`` across a folio boundary, healing hyphenated Greek words."""
    next_clean = nxt.strip()
    if _HYPHEN_END_RE.search(prev):
        return _HYPHEN_END_RE.sub(r"\1", prev) + next_clean
    return prev.rstrip() + " " + next_clean


def compile_unit_greek_body(
    unit: dict[str, Any],
    folios_dir: Path,
) -> tuple[str, list[str]]:
    """Compile de-paginated Greek RST body for one unit from ``folios/<NNNN>.rst``.

    Heals cross-folio hyphenated Greek words and mid-sentence folio turns cleanly while
    preserving inline ``.. picture::`` directives wired at the folio layer.

    Args:
        unit: Unit metadata dictionary from ``structure_map.json["units"]``.
        folios_dir: Path to ``resources/<edition>/folios/``.

    Returns:
        Tuple ``(compiled_rst_body, referenced_local_svgs)``.
    """
    unit_id = str(unit["unit_id"])
    fids: list[str] = [str(f) for f in unit.get("folios") or []]

    assembled: list[str] = []
    referenced_svgs: list[str] = []
    seen_svgs: set[str] = set()

    for fid in fids:
        folio_path = folios_dir / f"{fid}.rst"
        sliced_lines = slice_folio_for_unit(
            folio_path.read_text(encoding="utf-8"),
            unit_id,
            book_docsrc=BOOK_DOCSRC,
        )
        raw_blocks = _split_rst_blocks(sliced_lines)
        blocks: list[str] = []
        for blk in raw_blocks:
            first = blk.strip().splitlines()[0].strip() if blk.strip() else ""
            if _SUPERSEDED_PNG_PIC_RE.match(first):
                continue
            m_svg = _LOCAL_SVG_PIC_RE.match(first)
            if m_svg:
                svg_name = m_svg.group(1)
                if svg_name not in seen_svgs:
                    seen_svgs.add(svg_name)
                    referenced_svgs.append(svg_name)
            blocks.append(blk)

        if not blocks:
            continue

        if assembled:
            leading_pics: list[str] = []
            idx = 0
            while idx < len(blocks) and _is_picture_block(blocks[idx]):
                leading_pics.append(blocks[idx])
                idx += 1
            if idx < len(blocks) and _needs_prose_continuation(assembled[-1], blocks[idx]):
                assembled[-1] = _join_prose(assembled[-1], blocks[idx])
                assembled.extend(leading_pics)
                assembled.extend(blocks[idx + 1 :])
                continue

        assembled.extend(blocks)

    body = "\n\n".join(assembled).strip()
    return body, referenced_svgs


def _indent_container(body: str, rst_class: str = "greek-text") -> str:
    """Wrap ``body`` inside ``.. container:: <rst_class>`` with 3-space indentation."""
    indented_lines = [f"   {ln}" if ln.strip() else "" for ln in body.splitlines()]
    return f".. container:: {rst_class}\n\n" + "\n".join(indented_lines).rstrip()


def _sync_unit_svgs_and_prune_pngs(
    *,
    svg_names: list[str],
    plate_folios_dir: Path,
    target_dir: Path,
    write: bool,
) -> list[str]:
    """Copy calibrated SVGs from ``resources/synagoge/folios/`` and prune superseded ``.g*.png`` files."""
    changed: list[str] = []
    seen: set[str] = set()
    for svg_name in svg_names:
        if svg_name in seen:
            continue
        seen.add(svg_name)
        src_svg = plate_folios_dir / svg_name
        if src_svg.is_file():
            dst_svg = target_dir / svg_name
            if _write_bytes_if_changed(dst_svg, src_svg.read_bytes(), write=write):
                changed.append(svg_name)

    if target_dir.is_dir():
        for png_path in sorted(target_dir.glob("*.g*.png")):
            svg_sibling = target_dir / png_path.with_suffix(".svg").name
            if svg_sibling.is_file() or png_path.with_suffix(".svg").name in seen:
                if write:
                    png_path.unlink()
                changed.append(f"pruned:{png_path.name}")
    return changed


def _render_wrapped_track(
    *,
    src_path: Path,
    anchors: list[str],
    fm_fields: list[tuple[str, str]],
    default_title: str,
    extra_footer: str = "",
) -> str:
    """Wrap a curated source track (``en``, ``summaries``, ``notes``) with canonical frontmatter."""
    raw = src_path.read_text(encoding="utf-8") if src_path.is_file() else ""
    _src_meta, raw_body = _split_source_meta_and_body(raw)
    src_anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    body = re.split(r"\n+\.\.\s+container::\s+provenance-colophon\b", body)[0].strip()

    all_anchors = _dedupe_anchors([*anchors, *src_anchors])
    parts: list[str] = [_format_frontmatter(fm_fields)]
    if all_anchors:
        parts.append("\n".join(f".. _{a}:" for a in all_anchors))
    if not _body_starts_with_h1(body):
        parts.append(_rst_heading(default_title, "="))
    if body:
        parts.append(body)
    if extra_footer:
        parts.append(extra_footer.strip())
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def _build_folio_records(
    folios: list[str],
    folios_dir: Path,
    smap_folios: dict[str, Any],
) -> list[FolioRecord]:
    """Construct ``FolioRecord`` objects for deterministic GitHub provenance rendering."""
    records: list[FolioRecord] = []
    for fid in folios:
        rst_path = folios_dir / f"{fid}.rst"
        if rst_path.is_file():
            records.append(parse_folio_rst(rst_path, structure_entry=smap_folios.get(fid)))
    return records


def _render_root_assets(
    syn_dir: Path,
    book_docsrc: Path,
    *,
    write: bool,
) -> list[str]:
    """Compile Book Root ``title-el.rst`` and ``summary.rst`` from ``resources/synagoge/``."""
    changed: list[str] = []

    title_el_src = syn_dir / "frontmatter" / "title-el.rst"
    if title_el_src.is_file():
        if _write_if_changed(book_docsrc / "title-el.rst", title_el_src.read_text(encoding="utf-8"), write=write):
            changed.append("title-el.rst")

    root_sum_src = syn_dir / "summaries" / "index.rst"
    if root_sum_src.is_file():
        fm = [
            ("layout", "book"),
            ("type", "summary"),
            ("title", "Mathematical Collection — Summary"),
            ("canonical_id", "Synagoge (Summary)"),
            ("breadcrumb_title", "Summary"),
            ("folio", "synagoge:0031"),
            ("folios", "hultsch_1876_vol1:0063, hultsch_1877_vol2:0179, synagoge:0031"),
            ("tracks", ROOT_TRACKS),
            (
                "excerpt",
                "Book-level analytical overview of Pappus of Alexandria's Synagoge (Books III, IV, V, VII & VIII) linking Hultsch's Greek text to exact SymPy constructions.",
            ),
        ]
        rendered = _render_wrapped_track(
            src_path=root_sum_src,
            anchors=["synagoge-summary"],
            fm_fields=fm,
            default_title="Mathematical Collection — Summary",
        )
        if _write_if_changed(book_docsrc / "summary.rst", rendered, write=write):
            changed.append("summary.rst")

    return changed


def assemble_edition(
    edition_slug: str,
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Deterministically audit and compile one Hultsch *Synagoge* witness edition.

    Args:
        edition_slug: Key in ``EDITIONS`` (``hultsch_1876_vol1``, ``hultsch_1877_vol2``,
            or ``synagoge``).
        repo_root: Repository root override (defaults to detected ``geometor/pappus``).
        write: Write compiled files to ``docsrc/synagoge/`` when True.
        check: Dry-run verification mode (forces ``write=False`` and fails if diffs exist).

    Returns:
        JSON-serializable assembly report dictionary compatible with ``publish assemble``.
    """
    if edition_slug not in EDITIONS:
        raise KeyError(
            f"Unknown edition {edition_slug!r}; expected one of {', '.join(sorted(EDITIONS))}"
        )

    cfg = EDITIONS[edition_slug]
    do_write = bool(write) and not bool(check)
    root = Path(repo_root).expanduser().resolve() if repo_root else default_repo_root()
    ed_dir = root / "resources" / cfg.edition_slug
    folios_dir = ed_dir / "folios"
    syn_dir = root / "resources" / "synagoge"
    plate_folios_dir = syn_dir / "folios"
    book_docsrc = root / "docsrc" / cfg.book_docsrc

    smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
    smap_folios: dict[str, Any] = dict(smap.get("folios") or {})
    smap_books: dict[str, Any] = dict(smap.get("books") or {})
    smap_units: list[dict[str, Any]] = list(smap.get("units") or [])
    containers: list[dict[str, Any]] = list(smap.get("collections") or [])

    audit = audit_edition_structure(ed_dir)

    diffs: list[str] = []
    written_files: list[str] = []

    # 1. Sync declarative .. collection:: containers (Book Root and/or Book III–VIII hubs)
    coll_results = sync_collection_containers(book_docsrc, containers, write=do_write)
    for cr in coll_results:
        if cr.get("changed"):
            rel_c = str(cr.get("path") or "index.rst")
            diffs.append(rel_c)
            if do_write:
                written_files.append(rel_c)

    # 2. If synagoge edition, sync Book Root title-el.rst and summary.rst
    if cfg.owns_root:
        for rel_changed in _render_root_assets(syn_dir, book_docsrc, write=do_write):
            diffs.append(rel_changed)
            if do_write:
                written_files.append(rel_changed)

    # 3. Compile book-level summary.rst, notes.rst, and book-level SVGs for each owned book
    for bk_slug, bk_info in sorted(smap_books.items()):
        bk_dir = book_docsrc / bk_slug
        bk_folios_csv = str(bk_info.get("folios") or "")
        bk_first_folio = bk_folios_csv.split(",")[0].strip() if bk_folios_csv else ""
        bk_svgs = list(bk_info.get("svgs") or [])

        for chg in _sync_unit_svgs_and_prune_pngs(
            svg_names=bk_svgs,
            plate_folios_dir=plate_folios_dir,
            target_dir=bk_dir,
            write=do_write,
        ):
            rel_g = f"{bk_slug}/{chg}"
            diffs.append(rel_g)
            if do_write:
                written_files.append(rel_g)

        sum_src = syn_dir / "summaries" / f"{bk_slug}.rst"
        if sum_src.is_file():
            sum_fm = [
                ("layout", "book"),
                ("title", str(bk_info.get("summary_title") or f"{bk_slug} · Summary")),
                ("order", str(bk_info.get("summary_order") or "90")),
                ("folio", bk_first_folio),
                ("folios", bk_folios_csv),
            ]
            rendered_bsum = _render_wrapped_track(
                src_path=sum_src,
                anchors=list(bk_info.get("summary_anchors") or []),
                fm_fields=sum_fm,
                default_title=str(bk_info.get("summary_title") or f"{bk_slug} · Summary"),
            )
            if _write_if_changed(bk_dir / "summary.rst", rendered_bsum, write=do_write):
                rel_bs = f"{bk_slug}/summary.rst"
                diffs.append(rel_bs)
                if do_write:
                    written_files.append(rel_bs)

        not_src = syn_dir / "notes" / f"{bk_slug}.rst"
        if not_src.is_file():
            not_fm = [
                ("layout", "book"),
                ("title", str(bk_info.get("notes_title") or f"{bk_slug} · Notes")),
                ("order", str(bk_info.get("notes_order") or "91")),
                ("folio", bk_first_folio),
                ("folios", bk_folios_csv),
            ]
            rendered_bnot = _render_wrapped_track(
                src_path=not_src,
                anchors=list(bk_info.get("notes_anchors") or []),
                fm_fields=not_fm,
                default_title=str(bk_info.get("notes_title") or f"{bk_slug} · Notes"),
            )
            if _write_if_changed(bk_dir / "notes.rst", rendered_bnot, write=do_write):
                rel_bn = f"{bk_slug}/notes.rst"
                diffs.append(rel_bn)
                if do_write:
                    written_files.append(rel_bn)

    # 4. Compile every atomic unit owned by this edition across 4 synchronized tracks + SVGs
    units_out: list[dict[str, Any]] = []
    for umeta in smap_units:
        slug = str(umeta["slug"])
        unit_dir = book_docsrc / slug
        order_val = int(umeta.get("order") or 1)
        canon_id = str(umeta.get("canonical_id") or slug)
        canon_el = str(umeta.get("canonical_id_el") or f"{canon_id}.el")
        canon_sum = str(umeta.get("canonical_id_summary") or f"{canon_id}.summary")
        canon_not = str(umeta.get("canonical_id_notes") or f"{canon_id}.notes")
        title_en = str(umeta.get("title_en") or canon_id)
        title_el = str(umeta.get("title_el") or title_en)
        title_sum = str(umeta.get("title_summary") or f"{title_en} — Summary")
        title_not = str(umeta.get("title_notes") or f"{title_en} — Notes")
        rubric_el = str(umeta.get("rubric_el") or "")
        excerpt = str(umeta.get("excerpt") or "")
        pages_str = str(umeta.get("pages") or "")
        header_pics_el: list[str] = list(umeta.get("header_pictures_el") or [])

        fids: list[str] = [str(f) for f in umeta.get("folios") or []]
        plate_fids: list[str] = [str(f) for f in umeta.get("plate_folios") or []]

        qual_folios: list[str] = [f"{cfg.edition_slug}:{fid}" for fid in fids]
        for pf in plate_fids:
            qpf = f"synagoge:{pf}"
            if qpf not in qual_folios:
                qual_folios.append(qpf)
        folio_first = qual_folios[0] if qual_folios else ""
        folios_csv = ", ".join(qual_folios)

        changed_files: list[str] = []

        # Compile Greek body directly from resources/<edition>/folios/<NNNN>.rst
        greek_body, inline_svgs = compile_unit_greek_body(umeta, folios_dir)
        all_svgs = list(dict.fromkeys([*(umeta.get("svgs") or []), *inline_svgs]))

        # Sync calibrated SVGs & prune superseded .g*.png files in unit_dir
        changed_files.extend(
            _sync_unit_svgs_and_prune_pngs(
                svg_names=all_svgs,
                plate_folios_dir=plate_folios_dir,
                target_dir=unit_dir,
                write=do_write,
            )
        )

        # Track 1: English primary track -> index.rst
        en_fm = [
            ("order", str(order_val)),
            ("layout", "book"),
            ("type", "book"),
            ("title", title_en),
            ("canonical_id", canon_id),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("excerpt", excerpt),
            ("tracks", UNIT_TRACKS),
        ]
        rendered_en = _render_wrapped_track(
            src_path=syn_dir / "en" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_en") or []),
            fm_fields=en_fm,
            default_title=title_en,
        )
        if _write_if_changed(unit_dir / "index.rst", rendered_en, write=do_write):
            changed_files.append("index.rst")

        # Track 2: Original Greek compiled from folios/<NNNN>.rst -> el.rst
        el_fm = _format_frontmatter(
            [
                ("order", str(order_val)),
                ("layout", "book"),
                ("type", "book"),
                ("title", title_el),
                ("canonical_id", canon_el),
                ("folio", folio_first),
                ("folios", folios_csv),
                ("tracks", UNIT_TRACKS),
            ]
        )
        el_anchors = _dedupe_anchors(list(umeta.get("anchors_el") or []))
        el_parts: list[str] = [el_fm]
        if el_anchors:
            el_parts.append("\n".join(f".. _{a}:" for a in el_anchors))
        el_parts.append(_rst_heading(title_el, "="))
        if rubric_el:
            el_parts.append(f".. rubric:: {rubric_el}")
        for pic_block in header_pics_el:
            el_parts.append(pic_block.strip())
        el_parts.append(_indent_container(greek_body, "greek-text"))
        rendered_el = "\n\n".join(p for p in el_parts if p).rstrip() + "\n"
        if _write_if_changed(unit_dir / "el.rst", rendered_el, write=do_write):
            changed_files.append("el.rst")

        # Track 3: Analytical Summary -> summary.rst
        sum_fm = [
            ("order", str(order_val)),
            ("layout", "book"),
            ("type", "book"),
            ("title", title_sum),
            ("canonical_id", canon_sum),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", UNIT_TRACKS),
        ]
        rendered_sum = _render_wrapped_track(
            src_path=syn_dir / "summaries" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_summary") or []),
            fm_fields=sum_fm,
            default_title=title_sum,
        )
        if _write_if_changed(unit_dir / "summary.rst", rendered_sum, write=do_write):
            changed_files.append("summary.rst")

        # Track 4: Scholarly Notes + deterministic GitHub provenance colophon -> notes.rst
        folio_records = _build_folio_records(fids, folios_dir, smap_folios)
        colophon = render_provenance_colophon(
            folio_records,
            repo_root=root,
            gh_org=GH_ORG,
            gh_repo=GH_REPO,
            gh_branch=GH_BRANCH,
            unit_rel_docsrc=f"{cfg.book_docsrc}/{slug}",
        )
        not_fm = [
            ("order", str(order_val)),
            ("layout", "book"),
            ("type", "book"),
            ("title", title_not),
            ("canonical_id", canon_not),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", UNIT_TRACKS),
        ]
        rendered_not = _render_wrapped_track(
            src_path=syn_dir / "notes" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_notes") or []),
            fm_fields=not_fm,
            default_title=title_not,
            extra_footer=colophon,
        )
        if _write_if_changed(unit_dir / "notes.rst", rendered_not, write=do_write):
            changed_files.append("notes.rst")

        for cf in changed_files:
            rel_u = f"{slug}/{cf}"
            diffs.append(rel_u)
            if do_write:
                written_files.append(rel_u)

        units_out.append(
            {
                "unit": slug,
                "canonical_id": canon_id,
                "folios": fids,
                "plate_folios": plate_fids,
                "pages": pages_str,
                "svgs": all_svgs,
                "changed_files": changed_files,
            }
        )

    audit_ok = bool(audit.get("ok"))
    return {
        "edition": cfg.edition_slug,
        "book_docsrc": cfg.book_docsrc,
        "audit": audit,
        "audit_ok": audit_ok,
        "ok": audit_ok and (do_write or not diffs),
        "collections": coll_results,
        "collections_count": len(coll_results),
        "units": units_out,
        "units_count": len(units_out),
        "diffs": [] if do_write else diffs,
        "written": written_files,
    }


assemble_book = assemble_edition


def assemble_all(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble every Hultsch *Synagoge* witness edition registered in ``EDITIONS``.

    Args:
        repo_root: Repository root override.
        write: Write compiled files when True.
        check: Dry-run diff check mode.

    Returns:
        Combined report covering all three Hultsch editions.
    """
    editions_out = [
        assemble_edition(slug, repo_root=repo_root, write=write, check=check)
        for slug in sorted(EDITIONS)
    ]
    all_ok = bool(editions_out) and all(bool(item.get("ok")) for item in editions_out)
    return {
        "ok": all_ok,
        "editions": editions_out,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for ``python -m geometor.pappus.assemble``.

    Args:
        argv: Optional command-line argument list.

    Returns:
        Zero exit code on success, non-zero on audit or drift failure.
    """
    parser = argparse.ArgumentParser(
        description="Assemble GEOMETOR Pappus Synagoge Book Codex deterministically from archival folios.",
    )
    parser.add_argument(
        "--edition",
        choices=sorted(EDITIONS),
        default=None,
        help="Assemble a single Hultsch edition (default: assemble all three editions).",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Path to repository root (default: auto-detected).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and diff check without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit compact JSON assembly report.",
    )
    args = parser.parse_args(argv)

    targets = [args.edition] if args.edition else sorted(EDITIONS)
    results = [
        assemble_edition(ed, repo_root=args.repo, write=not args.check, check=args.check)
        for ed in targets
    ]
    overall_ok = all(bool(r["ok"]) for r in results)

    if args.as_json:
        payload: Any = results[0] if len(results) == 1 else {"ok": overall_ok, "editions": results}
        print(json.dumps(payload, indent=2, default=str))
    else:
        mode = "CHECK" if args.check else "ASSEMBLED"
        for res in results:
            audit = res["audit"]
            print(
                f"[{mode}] pappus:{res['edition']} -> docsrc/{res['book_docsrc']}: "
                f"{audit['content_folios']}/{audit['total_scans']} content folios, "
                f"graphics={audit['total_graphics']}, "
                f"units={res['units_count']}, diffs={len(res['diffs'])}, "
                f"audit_ok={res['audit_ok']}"
            )
            for diff_item in res["diffs"][:15]:
                print(f"  ! diff -> {diff_item}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
