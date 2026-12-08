:order: 1
:layout: book
:type: section
:title: Proposition 1 — Summary
:canonical_id: Syn. IV.1.summary
:folio: hultsch_1876_vol1:0209
:folios: hultsch_1876_vol1:0209, hultsch_1876_vol1:0211
:tracks: English: index | Greek: el | Summary: summary | Notes: notes

Proposition 1 — Summary
=======================

.. rubric:: Generalized Parallelogram Area Theorem — Exact Symbolic Invariants & 10-Variable Ring

1. Constructive Structural Decomposition (Given / Construct / Demonstrate)
--------------------------------------------------------------------------

* **Given**: Arbitrary triangle :math:`\triangle ABC` with vertices :math:`A, B, C` and arbitrary lateral vectors :math:`\vec{u}, \vec{w}` defining parallelograms :math:`ABDE` and :math:`ACFG`.
* **Construct**: Intersection :math:`H = DE \cap FG`, apex vector :math:`\vec{v} = A - H`, and base parallelogram :math:`BCML` with :math:`L = B + \vec{v}`, :math:`M = C + \vec{v}`.
* **Demonstrate**: :math:`\operatorname{Area}(ABDE) + \operatorname{Area}(ACFG) = \operatorname{Area}(BCML)`.

2. 10-Variable Polynomial Ring Identity
---------------------------------------

Implemented in :func:`geometor.pappus.verify_pappus_area_symbolic`, the signed cross-product area identity vanishes identically over :math:`\mathbb{Z}[x_A, y_A, x_B, y_B, x_C, y_C, u_1, v_1, u_2, v_2]`.
