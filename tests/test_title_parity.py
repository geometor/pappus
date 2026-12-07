"""Publication-grade Hultsch/Pappus title parity, track-language, and hygiene tests."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = REPO_ROOT / "docsrc" / "synagoge"
ASSEMBLE_PY = REPO_ROOT / "src" / "geometor" / "pappus" / "assemble.py"
SOURCES_DIR = REPO_ROOT / "docsrc" / "sources"

_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_UNDERLINE_CHARS = set("=-~^\"+#*`")

_ALLOWED_EN_H1_RE = re.compile(
    r"^(?:"
    r"Mathematical Collection"
    r"|Book (?:III|IV|V|VII|VIII)(?: — Preface)?"
    r"|Chapters? \d+(?:–\d+)?(?:, \d+–\d+)?(?: — Corollary)?"
    r"|Propositions? \d+(?:–\d+)?"
    r"|Lemma (?:III|V|XII|XIII)"
    r"|On the Three Medieties"
    r"|Instrumental Problem on a Cylinder"
    r")$"
)

_ALLOWED_EL_H1_RE = re.compile(
    r"^(?:"
    r"Βιβλίον [ΓΔΕΖΗ]ʹ — Κεφάλαι(?:ον|α) [α-ωϛϟʹ–]+"
    r"|Κεφάλαια [α-ωϛϟʹ–]+(?:, [α-ωϛϟʹ–]+)?"
    r"|Κεφάλαιον [α-ωϛϟʹ]+ — Πόρισμα"
    r"|Πρότασις [α-ωϛϟʹ]+"
    r"|Προτάσεις [α-ωϛϟʹ–]+"
    r"|Λῆμμα [α-ωϛϟʹ]+"
    r"|Περὶ τῶν τριῶν μεσοτήτων"
    r"|Πρόβλημα ὀργανικὸν ἐπὶ κυλίνδρου"
    r")$"
)

_FORBIDDEN_EDITORIAL_TOKENS = (
    ":math:",
    "\\mathbb",
    "Q(phi)",
    "Q(φ)",
    "Golden-Section",
    "Guldin",
    "Γουλδίν",
    "χρυσοῦς",
    "χρυσοῦ",
    "Hultsch",
    "Greek",
    "pp.",
)


def _parse_frontmatter_and_headings(
    rst_path: Path,
) -> tuple[dict[str, str], str, list[tuple[int, str, str]]]:
    """Return ``(frontmatter, first_h1, all_headings)`` for an RST file."""
    lines = rst_path.read_text(encoding="utf-8").splitlines()
    meta: dict[str, str] = {}
    idx = 0
    while idx < len(lines):
        s = lines[idx].strip()
        if not s:
            idx += 1
            if meta:
                break
            continue
        m = _META_LINE_RE.match(s)
        if m:
            meta[m.group(1)] = m.group(2).strip()
            idx += 1
            continue
        break

    headings: list[tuple[int, str, str]] = []
    first_h1 = ""
    i = 0
    while i < len(lines) - 1:
        s = lines[i].strip()
        nxt = lines[i + 1].strip()
        if (
            s
            and not s.startswith((":", "..", "|"))
            and nxt
            and len(nxt) >= 3
            and len(set(nxt)) == 1
            and nxt[0] in _UNDERLINE_CHARS
        ):
            headings.append((i + 1, s, nxt))
            if nxt[0] == "=" and not first_h1:
                first_h1 = s
            i += 2
            continue
        i += 1
    return meta, first_h1, headings


def _codex_rst_files() -> list[Path]:
    """Return all compiled Book Codex RST files under ``docsrc/synagoge/``."""
    files: list[Path] = []
    for top in ("index.rst", "title-el.rst", "summary.rst"):
        p = BOOK_DIR / top
        if p.is_file():
            files.append(p)
    for bk_dir in sorted(BOOK_DIR.glob("book_*")):
        if bk_dir.is_dir():
            files.extend(sorted(bk_dir.rglob("*.rst")))
    return files


def test_authentic_hultsch_title_parity_english_and_greek() -> None:
    """Every ``index.rst`` and ``el.rst`` H1 uses authentic Hultsch headings without modern glosses."""
    en_count = 0
    el_count = 0
    excerpts_seen: list[str] = []

    for rst_path in _codex_rst_files():
        rel = rst_path.relative_to(BOOK_DIR).as_posix()
        meta, h1, _headings = _parse_frontmatter_and_headings(rst_path)
        assert h1, f"Missing H1 heading in {rel}"

        if rst_path.name == "index.rst":
            en_count += 1
            expected_meta_title = meta.get("book_title") if rel == "index.rst" else meta.get("title")
            assert expected_meta_title == h1, (
                f"Frontmatter title mismatch in {rel}: meta={expected_meta_title!r} vs H1={h1!r}"
            )
            assert _ALLOWED_EN_H1_RE.match(h1), (
                f"Non-authentic English H1 in {rel}: {h1!r}"
            )
            for forbidden in _FORBIDDEN_EDITORIAL_TOKENS:
                assert forbidden not in h1, f"Forbidden token {forbidden!r} in {rel} H1: {h1!r}"
            excerpt = meta.get("excerpt", "")
            assert len(excerpt) >= 40, f"Missing or too-short :excerpt: in {rel}"
            excerpts_seen.append(excerpt)

        elif rst_path.name == "el.rst":
            el_count += 1
            assert meta.get("title") == h1, (
                f"Frontmatter :title: mismatch in {rel}: meta={meta.get('title')!r} vs H1={h1!r}"
            )
            assert _ALLOWED_EL_H1_RE.match(h1), (
                f"Non-authentic Greek H1 in {rel}: {h1!r}"
            )
            assert not re.search(r"[A-Za-z]", h1), f"Latin characters in Greek H1 {rel}: {h1!r}"
            assert "·" not in h1, f"Invented middot subtitle in Greek H1 {rel}: {h1!r}"
            for forbidden in _FORBIDDEN_EDITORIAL_TOKENS:
                assert forbidden not in h1, f"Forbidden token {forbidden!r} in {rel} H1: {h1!r}"

        elif rst_path.name == "title-el.rst":
            assert h1 == "Πάππου Ἀλεξανδρέως Μαθηματικὴ Συναγωγή"
            assert meta.get("title") == h1

    assert en_count == 41  # 1 root + 5 book hubs + 35 atomic units
    assert el_count == 35

    # Verify rich descriptive topics moved cleanly into :excerpt: metadata for collection cards
    combined_excerpts = "\n".join(excerpts_seen).lower()
    for topic in (
        "golden-section",
        "arbelos",
        "hexagon",
        "cross-ratio",
        "harmonic",
        "baroulkos",
        "inclined plane",
        "sagacity of bees",
    ):
        assert topic in combined_excerpts, f"Expected topic {topic!r} preserved in :excerpt: cards"


def test_summary_notes_clean_headings_and_underline_lengths() -> None:
    """Every ``summary.rst`` and ``notes.rst`` has clean H1 parity and valid RST underlines everywhere."""
    summary_notes_count = 0
    for rst_path in _codex_rst_files():
        rel = rst_path.relative_to(BOOK_DIR).as_posix()
        meta, h1, headings = _parse_frontmatter_and_headings(rst_path)

        for lineno, heading, underline in headings:
            assert len(underline) >= len(heading), (
                f"Short RST underline in {rel}:{lineno}: {heading!r} ({len(heading)}) vs {len(underline)}"
            )
            assert ":math:" not in heading, f"Math role in heading {rel}:{lineno}: {heading!r}"

        if rst_path.name in ("summary.rst", "notes.rst"):
            summary_notes_count += 1
            assert meta.get("title") == h1, (
                f"Frontmatter :title: mismatch in {rel}: meta={meta.get('title')!r} vs H1={h1!r}"
            )
            allcaps = [
                w
                for w in re.findall(r"\b[A-Z]{4,}\b", h1)
                if not re.fullmatch(r"[IVXLCDM]+", w)
            ]
            assert not allcaps, f"Legacy ALL-CAPS token(s) {allcaps} in {rel} H1: {h1!r}"

    assert summary_notes_count == 81  # 1 root summary + 10 book summary/notes + 70 unit summary/notes


def test_hygiene_provenance_colophon_and_clean_sources() -> None:
    """Assembler uses ``render_provenance_colophon`` and keeps ``docsrc/sources/`` free of ``_stats.rst.inc``."""
    assemble_src = ASSEMBLE_PY.read_text(encoding="utf-8")
    assert "render_provenance_colophon" in assemble_src
    assert "render_provenance_table" not in assemble_src
    assert "emit_repo_stats_rst" not in assemble_src
    assert not (SOURCES_DIR / "_stats.rst.inc").exists()
