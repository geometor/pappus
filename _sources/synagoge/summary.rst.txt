:layout: book
:type: summary
:title: Mathematical Collection — Summary
:canonical_id: Synagoge (Summary)
:breadcrumb_title: Summary
:folio: synagoge:0031
:folios: hultsch_1876_vol1:0063, hultsch_1877_vol2:0179, synagoge:0031
:tracks: English: index | Greek: title-el | Summary: summary
:excerpt: Book-level analytical overview of Pappus of Alexandria's Synagoge (Books III, IV, V, VII & VIII) linking Hultsch's Greek text to exact SymPy constructions.

.. _synagoge-summary:

Mathematical Collection — Summary
=================================

.. rubric:: Analytical Overview of *Synagoge* Books III, IV, V, VII & VIII

Pappus of Alexandria's *Mathematical Collection* (*Μαθηματικὴ Συναγωγή*, c. 340 CE) is the principal late-antique synthesis of Greek higher geometry, preserving both lost Hellenistic masterpieces and original theorems that inaugurated projective geometry and theoretical mechanics.

Architectural Scope of the Five Edited Books
--------------------------------------------

1. **Book III · Problem Hierarchy & The Three Means** (*Hultsch I, pp. 30–84*): Addressed to :person:`Pandrosion <pandrosion>`, Book III establishes the classical distinction between *theorems* and *problems*, classifies geometric loci into *plane*, *solid*, and *linear* families, reviews Delian cube-duplication constructions, and unifies the arithmetic (:math:`A`), geometric (:math:`G`), and harmonic (:math:`H`) means inside a single semicircle satisfying :math:`A \cdot H = G^2`.
2. **Book IV · Generalized Area Theorem & Arbelos Circle Chain** (*Hultsch I, pp. 176–232*): Proposition 1 lifts :ref:`Euclid I.47 <euclid:i.47>` to arbitrary parallelograms on arbitrary triangles via pure affine shear (:ref:`Elements I.35 <euclid:i.35>`), while Propositions 14–18 prove the ancient *arbelos* theorem establishing :math:`y_n = n\,d_n` for an infinite tangent circle chain.
3. **Book V · Sagacity of Bees & Planar Isoperimetry** (*Hultsch I, pp. 304–336*): Following :person:`Zenodorus <zenodorus>`, Pappus opens with the celebrated philosophical preface on regular planar tessellations (:math:`n \in \{3, 4, 6\}`) and proves step by step that among equal-perimeter figures the regular hexagon outperforms squares and triangles and the circle exceeds every polygon.
4. **Book VII · The Treasury of Analysis & Projective Lemmas** (*Hultsch II, pp. 634–894*): Addressed to Hermodorus, Book VII defines *analysis* and *synthesis*, catalogs the 33-book *Topos Analyomenos*, states the three-/four-line locus problem and the Pappus–Guldinus centroid rule, and proves central-projection cross-ratio invariance (Prop. 129), harmonic conjugation (Prop. 131), and Pappus's Hexagon Collinearity Theorem (Props. 138–139).
5. **Book VIII · Architectonic Mechanics & Inscribed Hexagons** (*Hultsch III, pp. 1022–1102*): Surveys theoretical and instrumental mechanics, centroid invariance on triangles (Props. 1–3), the inclined plane (Prop. 9), :person:`Archimedes's <archimedes>` lever saying and :person:`Hero's <heron>` :term:`Baroulkos <baroulkos>` (Prop. 10), single-compass (*heni diastemati*) constructions, and the inscription of seven regular hexagons inside a circle (:math:`R = s_6\sqrt{7}`, Prop. 23).

Exact Symbolic & Cross-Corpus Verification
------------------------------------------

Every geometric theorem in this codex is paired with exact rational and algebraic-field constructions over :math:`\mathbb{Q}` and :math:`\mathbb{Q}(\phi)` in ``geometor.pappus``, linked bidirectionally to :doc:`/concordance/index` and sister **GEOMETOR** editions.
