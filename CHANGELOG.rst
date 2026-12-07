0.3.1 (2026-12-06)
------------------

- **Publication-Grade Title & Track-Language Parity**: Verified all 35 units and 5 book hubs across Books III, IV, V, VII, and VIII directly against the 300-DPI Hultsch (1876–1878) Vol. I–III Greek/Latin scans, removing ``:math:\mathbb{Q}(\phi)``, invented neo-Greek subtitles, and modern algebraic H1 glosses, standardizing Greek keraia numerals (``ʹ``, U+0374), correcting Book V Prop. 5 and Book VIII Hultsch Greek numbering, restoring authentic Hultsch rubrics (``Περὶ τῶν τριῶν μεσοτήτων``, ``Πρόβλημα ὀργανικὸν ἐπὶ κυλίνδρου``), and moving all scannable mathematical topics into ``:excerpt:`` collection cards and ``.. rubric::`` headers inside ``summary.rst`` and ``notes.rst``.
- **Provenance Colophon & Hygiene**: Upgraded ``src/geometor/pappus/assemble.py`` to use shared ``render_provenance_colophon``, preserved clean ``docsrc/sources/`` without ``_stats.rst.inc``, and added ``tests/test_title_parity.py``.
- **Verification**: Passed ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` errors/warnings), ``publish folio-links`` (582/582 badges resolved), ``pytest`` (73 passed), ``ruff`` (``0`` issues), title-parity validation (``0`` issues), and ``publish build --clean`` (``0`` warnings).

0.3.0 (2026-12-05)
------------------

- Standardized all three Friedrich Hultsch archival witness volumes (``resources/hultsch_1876_vol1/`` — 132 scans, 46 body folios; ``resources/hultsch_1877_vol2/`` — 47 scans, 12 body folios; ``resources/synagoge/`` — 445 scans, 62 content folios, 27 NCC-calibrated diagram crops/SVGs) into the canonical flat ``folios/`` Digital Scriptorium architecture with exact ``[x, y, w, h]`` bounding boxes, complete ``structure_map.json`` and ``folio_map.json``, and full ``publish folio`` side-by-side reviewability.
- Implemented deterministic three-edition assembler (``geometor.pappus.assemble``) compiling ``docsrc/synagoge/`` (6 collection containers, 35 units across Books III, IV, V, VII, VIII) strictly from ``resources/``, with footer-only qualified ``:folios:`` badges (582/582 resolved), book-root summary, cross-folio Greek hyphen healing, verified Euclid InterSphinx links, and cold-rebuild byte-for-byte parity tests across all 185 assembled files (``tests/test_assemble.py``).
- Retired legacy ``extracted_text/`` and ``extracted_graphics/`` directories and pruned 27 superseded raster diagram PNGs from ``docsrc/synagoge/`` while preserving them in ``resources/synagoge/folios/`` for side-by-side folio review.
- Verified with ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` issues, ``0`` advisories), ``pytest`` (70 passed), ``ruff`` (0 issues), and clean Sphinx build (0 warnings).

0.2.5 (2026-11-29)
------------------

- Removed legacy ``mathjax3_config`` override from ``docsrc/conf.py`` to inherit ``photon-platform/publish`` ``v0.6.0`` MathJax v4 click-to-zoom and unified ``GeometorStage`` assets; refreshed social banners and rebuilt documentation.

0.2.4 (2026-11-15)
------------------

- Rebuilt codex documentation with ``photon-platform/publish`` ``v0.4.6`` so every inline ``.euclid-graphic`` SVG carries explicit ``viewBox`` pixel dimensions, per-diagram scoped ``<style>`` rules, and Nocturnal Codex dark/light theme parity.

0.2.3 (2026-11-15)
------------------

- Ensure canonical GEOMETOR ``logo.png`` and ``favicon.ico`` brand assets are provisioned in ``docsrc/_static/`` and rendered in site headers and browser tabs.

0.2.2 (2026-11-14)
------------------

- Standardized top-level ``About`` page (``docsrc/about/index.rst`` promoted to top header ``:order: 10``) with the three-pillar GEOMETOR semantic-extraction mission and archival provenance; retired ``docsrc/mission/`` stubs cleanly into Home and ``About``.

0.2.1 (2026-11-14)
------------------

- Standardized Book Title Page, top-level header navigation (``Book``, ``People``, ``Bibliography``, ``Usage``), Reader's Guide (``docsrc/usage/``), featured Author and Translator profiles in People, and English structural terminology.

0.2.0 (2026-11-12)
------------------

- **Multi-Track *Synagoge* Book Codex** (``docsrc/synagoge/``): Added a 5-unit, 4-track
  (``-en``, ``-el``, ``-summary``, ``-notes``) Book Codex (:layout: ``book``) covering
  **Books III, IV, V, VII, and VIII** of Pappus of Alexandria's *Synagoge* (*Μαθηματικὴ
  Συναγωγή*, c. 340 CE), pairing Friedrich Hultsch's 1876–1878 critical polytonic Greek text
  with 100% original GEOMETOR English translations, bidirectional ``geometor/euclid`` citation
  concordance, *Index Nominum*, bibliography, and Greek/Latin mathematical glossary.
- **Exact Symbolic *Synagoge* Demonstrations** (``geometor.pappus.synagoge_demos``):

  - ``construct_three_means`` (*Book III, Props. 28–30*): arithmetic, geometric, and harmonic
    means inside a single semicircle ($A \cdot H = G^2$) with exact orthogonal foot projection
    $F$ and external harmonic tangent conjugate $(A, C; D, T) = -1$ over $\mathbb{Q}$ and
    $\mathbb{Q}(\phi)$.
  - ``construct_pappus_area_theorem`` & ``verify_pappus_area_symbolic`` (*Book IV, Prop. 1*):
    Pappus's equiaffine parallelogram generalization of *Elements* I.47 plus a universal
    10-variable polynomial proof over $\mathbb{Z}$.
  - ``construct_pappus_arbelos_chain`` & ``verify_arbelos_chain_symbolic`` (*Book IV,
    Props. 14–18*): infinite tangent circle chain inside the *arbelos* in 100% rational
    coordinates proving $y_n = n\,d_n = 2n\,r_n$ and focal ellipse locus invariance.
  - ``verify_honeycomb_isoperimetry`` & ``construct_honeycomb_isoperimetry`` (*Book V, Prop. 1
    & Book VIII, Prop. 23*): Diophantine proof of unique regular planar tessellations
    $n \in \{3, 4, 6\}$, exact $\mathbb{Q}(\sqrt{3})$ area ratios, and 7-hexagon circle
    inscription ($R = s_6\sqrt{7}$).

- **Sphinx Extension, CLI & Gallery Expansion**: Added ``geometor.pappus.sphinx_ext``
  (registering the ``-el`` Greek companion track and offline sibling ``objects.inv``
  intersphinx), ``pappus synagoge`` and ``pappus build --synagoge`` CLI commands, 6 new
  ``.euclid-graphic`` SVGs (24 total), 4 new standalone ``demos/`` scripts (9 total), and
  comprehensive ``tests/test_synagoge.py`` verification.

0.1.0 (2026-11-11)
------------------

- Modernized repository to PEP 621 ``pyproject.toml`` (``name = "geometor-pappus"``, Python ``>=3.13``, ``ruff`` type/docstring enforcement) and ``src/geometor/pappus/`` namespace layout.
- Added ``geometor.pappus.projective`` with exact SymPy cross-ratios, Book VII Prop. 129 central perspectivities, Wildberger quadrances and spreads, algebraic fourth harmonic conjugates, Veronese :math:`6 \times 6` coconicity (``are_coconic``, ``conic_equation_through_points``), Chasles observer-independent conic cross-ratios (``conic_cross_ratio``), and collinear harmonic/golden range scanners integrated with ``geometor.divine``.
- Added ``geometor.pappus.constructions`` implementing ``construct_pappus_hexagon`` (*Synagoge* VII.138 & VII.139, ideal cross-join handling, homologous ``square``/``circle``/``diamond`` triangles), ``construct_pappus_configuration`` (all 6 :math:`S_3` permutations and Steiner Star concurrency points :math:`S_+, S_-`), ``construct_harmonic_fourth`` (straightedge complete quadrilateral), and ``verify_pappus_symbolic``.
- Added ``geometor.pappus.pascal`` implementing Blaise Pascal's *Hexagrammum Mysticum* (1640) across circles and ellipses (``construct_pascal_hexagon``), bi-triangle :math:`S_3` Steiner concurrency families (``construct_pascal_steiner_family``), complete homogeneous enumeration of all 15 chords, 45 diagonal points, 60 Pascal lines, 20 Steiner points, 60 Kirkman points, and 15 Plücker lines (``enumerate_hexagrammum_mysticum``), universal symbolic proof ``verify_pascal_symbolic``, and emergent golden conic section ``/ M25 P4 P0 /``.
- Added ``geometor.pappus.render`` and ``pappus`` CLI (``build``, ``inspect``, ``harmonics``, ``pascal``) producing 18 dark/light-aware interactive ``svg.euclid-graphic`` figures (including smooth ``<circle>`` and ``<ellipse>`` conics).
- Added five standalone runnable demonstrations in ``demos/`` and a 59-test ``pytest`` verification suite in ``tests/test_pappus.py``.
- Authored interactive Sphinx documentation under ``docsrc/`` with step-by-step ``:g:`` walkthroughs and five theorem dossiers.

0.0.1 (2022-12-22)
------------------

- Initial repository scaffold, ``pappus.py`` six-permutation harmonic exploration, and ``pappus-3.py`` type-triangle investigation.
