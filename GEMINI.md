# GEOMETOR • `pappus` (`geometor/pappus`)

Multi-Track Book Codex of **Pappus of Alexandria's** *Synagoge* (*Μαθηματικὴ Συναγωγή*, c. 340 CE, Books III, IV, V, VII & VIII) paired with exact symbolic projective and classical geometry constructions (`SymPy`, `geometor.model`, `geometor.divine`).

## Dual Architecture

### A. Multi-Track *Synagoge* Book Codex (`docsrc/synagoge/`, `:layout: book`)
- **Primary Sources**: Hultsch's 3-vol critical Greek edition (1876–1878, verified via 300 DPI scan vision), Commandino's Latin (1588), Heath commentary, and original GEOMETOR English translations across synchronized 4-track units (`-en`, `-el`, `-summary`, `-notes`):
  - `book-3-three-means` (A/G/H semicircle means, Delian problem)
  - `book-4-area-and-arbelos` (parallelogram area theorem, arbelos circle chain $y_n = n\,d_n$)
  - `book-5-sagacity-of-bees` (planar tessellations, honeycomb isoperimetry, Archimedean solids)
  - `book-7-domain-of-analysis` (Treasury of Analysis, Pappus–Guldinus, cross-ratio VII.129, harmonic division VII.131, Pappus's Hexagon VII.138–139)
  - `book-8-mechanics` (centers of gravity, inclined plane, rusty compass, 7-hexagon circle inscription)
- **Guardrail**: Zero `.. py_file::` blocks in `docsrc/synagoge/`; bidirectional apparatus (`concordance`, `bibliography`, `persons`, `glossary`) wired to `euclid`, `elements`, `proclus`, `hilbert`, and `geometor.pappus`.

### B. Exact Symbolic Engine (`src/geometor/pappus/`)
- `projective.py`: Exact projective & conic invariants (`PHI`, `quadrance`, `line_spread`, `exact_line_meet`, `project_point`, `cross_ratio`, `harmonic_conjugate_point`, `find_harmonic_ranges`, `find_golden_sections`, `are_coconic`, `conic_cross_ratio`).
- `constructions.py`: Pappus Hexagon presets (`hexagon`, `parallel`, `steiner`, `harmonic`, `golden`), $S_3$ Steiner configuration, and `verify_pappus_symbolic`.
- `pascal.py`: Smooth-conic Pascal's *Hexagrammum Mysticum* (`construct_pascal_hexagon`, `enumerate_hexagrammum_mysticum`, `verify_pascal_symbolic`).
- `synagoge_demos.py`: Classical Books III/IV/V/VIII symbolic models & `build_synagoge_gallery`.
- `render.py`, `sphinx_ext.py`, `__main__.py`: Interactive SVG serializer, `-el` track extension, and `pappus` CLI (`build`, `inspect`, `harmonics`, `pascal`, `synagoge`).

## Verification Gates (Offline Sandbox)

Use the shared GEOMETOR workspace Python (avoid bare `uv run` inside `pappus/`):

```bash
ruff check src tests demos
/home/phi/PROJECTS/geometor/.venv/bin/python -m pytest -v
publish build
```
