# Repository Guardrails (`soundings-mediterranean`)

## Exploration Policy

Compute and attention are cheap. Deep rabbit holes, obscure archival leads, and exhaustive coastal scans are welcome; do not abandon a lead merely because it is narrow or a long shot.

## Real-Gain Rules (Anti-Sycophancy)

The failure mode to avoid is performative progress: turning ambiguous imagery, hand-read sketches, or small post-hoc counts into dramatic headlines. A crisp `"dead-end"` or `"inconclusive / exhausted on current imagery"` is always preferred over a forced confirmation.

- **Quarantine qualitative leads.** Never treat hand-digitized pixels from low-resolution video thumbnails (e.g., 480×360 previews), unverified historical sketches, or zero-degree-of-freedom fits (e.g., 2 landmarks for a 4-DOF similarity transform) as quantitative confirmation. Label them `qualitative lead / unvalidated`.
- **Do not hide behind disclaimers.** Writing `"no archaeological site is confirmed"` in the body does not excuse framing an inconclusive pattern as a breakthrough in a headline or commit title.
- **Report full search denominators and baselines.** Whenever sweeping over N placements or coastal squares, state N alongside a matched-water or shifted-control baseline. Mark dead-end or inconclusive follow-ups explicitly as `dead-end` or `inconclusive`.
- **Do not confuse offline assertions with physical truth.** Scripts checking frozen CSVs and photo SHA-256 digests prove deterministic self-consistency, not archaeological or bathymetric validity.
- **Use standard libraries and clean imports.** Prefer `rasterio` (already in `requirements.txt`) over extending hand-rolled GeoTIFF/COG byte-range parsers. Avoid `sys.path.insert` hacks in new code; place shared helpers in a shared module under `src/`.
- **Keep dependencies complete and portable.** Keep `requirements.txt` complete (include `Pillow` when scripts use `PIL`) and avoid unnecessary OS- or patch-pinned wheels unless needed for bit-exact replay.
- **Keep the repository root tidy and binaries out of Git.** Put new exploratory sub-study reports under `docs/reports/` or `notes/` rather than adding more top-level `ALLCAPS.md` files. Never commit new binaries or HTML bundles over 5 MB directly to Git; use Git LFS or Release assets.
- **Maintain license hygiene.** Root `LICENSE` is CC0 1.0 for original work, while `docs/plates` and `data/corona-coverage.csv` carry CC BY-SA 4.0 material (`NOTICE.md`). Never add CC BY-SA, NC, or ND assets without updating `NOTICE.md` and `README.md`'s top-of-file license scope, and keep share-alike assets clearly segregated.

## Known Open Defects

1. `src/detect.py:layers` fetches only `B02`, `B03`, and `B08` and ignores Sentinel-2's `SCL` cloud/shadow classification layer, so dark cloud shadows can pass as water and bright turbid shallow water can be dropped.
2. `src/acquire.py:get` writes to relative `Path("chips")` without calling `p.parent.mkdir(parents=True, exist_ok=True)`.
3. `src/verify.py` audits only the original 387-window atlas, not the later `src/<theme>/` sub-studies.
4. `requirements.txt` omits `Pillow` (used by `src/trail/plate.py`, `src/arcs/plates.py`, `src/cape/plate.py`, `src/channels/plot.py`, `src/straits/plate.py`, and `src/traces/figures.py`).
5. `src/trail/run.py` hashes live upstream WFS/WMS/PDF responses; upstream re-encoding or metadata changes will break online replay.

## Verification

Before pushing, run from the repository root:

```bash
python .github/scripts/check_guardrails.py
python -m unittest discover -s tests -v
python src/verify.py
```

Also run any offline sub-study checks that do not require external downloads or unbundled caches.
