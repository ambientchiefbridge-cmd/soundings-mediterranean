# Reproduce the Cabuel and Corsica tests

Start in the repository root. Use the [mainland dependencies](../banks/README.md), Python 3.11 or later and Pillow. The reference run used Python 3.14. The two plates use Arial or DejaVu Sans. A different typeface or library build may change pixels. The first command checks the published summaries, joins and bundled photos without network access.

```sh
python src/arcs/run.py
python src/arcs/run.py --cache scratch/arcs --out scratch/results --download
python src/arcs/run.py --cache scratch/arcs --out scratch/results
python src/arcs/run.py --out scratch/results
```

The second command reconstructs all numerical results and the two plates in a separate folder. The third reuses cached inputs offline. The fourth compares an existing run with the published CSVs. Do not use Python’s optimized mode, which suppresses assertions. Use a fresh dedicated cache when changing detectors. Grid fits are cached by source checksum. Allow roughly 15 GB free for the retained byte ranges, decompressed sources, live habitat responses and working files. A partial range download can be resumed by rerunning the command. The service must support HTTP 206 responses. No API key is required.

* The [Corsica manifest](../../data/arcs/members.csv) gives half-open compressed byte ranges, decoded skips and lengths, CRC32 and SHA-256 for each file. [archive.py](../relief/archive.py) handles the range decoding. The [Cabuel subset](../../data/arcs/cabuel) uses [the mainland reader](../banks/replay.py) and contains the point, metadata and grid members from the earlier survey.
* [OFB responses](../../data/arcs/habitat_queries.csv) may change. Check any hash warnings and compare the new habitat table. [IGN aerial queries](../../data/arcs/photos.csv) record the frame, mosaic, size and SHA-256. The example files are original WMS responses. Replaying the measurements does not require downloading new photographs. The video review and decision to examine ten particular features are manual.

## Geometry and sampling

1. [rings.py](rings.py) extends the prior footprint index with the previous mainland grids, including local Giens files. Distances are shortest polygon-to-polygon distances in Lambert-93 metres. Count shallow nodes once where multiple file parts share a cell. The coverage band is −15 to −2.6 m IGN78. The circular search has a separate eligibility mask. [The earlier ridge detector](../relief/scan.py) and [pairing criteria](../banks/search.py) supply a straight-line comparison.
2. On each metre grid, fit radii of 8, 12, 18 and 26 m at centres spaced 3 m apart with smoothed elevation between −12 and −1.5 m. A square extending 7 m beyond the radius must contain elevations between −18 and −0.45 m throughout. This drops edges and gaps. Smooth using a Gaussian with standard deviation 0.9 m. At 36 azimuths starting from grid east, sample the rim and points 4 m to either side along the radius at the nearest grid nodes. A spoke passes if the rim exceeds both flanks by more than 0.12 m.
3. Require at least 16 raised spokes and either ten consecutive ones or at least 22 in total. Include runs straddling 0°. Rank by number raised, longest run, then median difference. Within each input grid, drop lower-ranked centres within the larger radius of an accepted fit. The total is a count of fits, with overlapping tests and strong size bias. It cannot be used as the number of objects or independent trials.
4. [check_points.py](check_points.py) measures each chosen pose at its unrounded positions in the matching Corsican point file. Take the median of all class-40 returns within 1.4 m of each of the three sample positions, requiring at least two per position. Compare each day's samples as well as pooled points. The date comes from column five in this 2017–18 product, using adjusted GPS seconds and the applicable 18 s offset. Some files have six columns and others have seven. Consecutive spokes can share returns.
5. [vegetation.py](vegetation.py) intersects a 384-segment circle and its disk with the OFB Posidonia layer. The metre-scale offsets on this 1:20,000 source are approximate. [local_check.py](local_check.py) evaluates the selected northern circle in a 151 × 151 m cutout, with two-metre radial bins and surrounding comparison centres on a 3 m lattice extending 54 m each way. Omit centres less than 16 m from the selected centre. The 36-node cover fraction differs slightly from the vector length fraction. None of these comparisons is a random sample.
6. [calibration.py](calibration.py) uses 32 placements per radius per scenario with random slopes, centre offsets and noise. Recovery means the intended radius was retained within 3 m of the injected centre. The patch-with-gap model subtracts a smaller smooth patch from a larger one. It is an idealized geometry test and does not simulate optical propagation, vegetation or archaeological prevalence.

## Cabuel

[cabuel.py](cabuel.py) keeps the earlier [B axis](../../data/channels/new/follow.csv), at 200° counterclockwise from grid east. Distances are measured beyond its 20 m test disk. Select classes 20 and 30 from the PACA release. Column six contains adjusted GPS seconds, unlike the Corsica files. The [2015 description, pp. 10–11](https://services.data.shom.fr/static/specifications/DC_Litto3D.pdf#page=10) gives the time origin and class definitions. The June 2012 observations precede the leap second at the end of that month.

The central band and two flanks at ±7 m are each 3.5 m wide. Within each segment, fit a shared longitudinal slope and three intercepts by least squares, requiring three or more returns per band. Subtract the higher flank intercept from the axis intercept. The second comparison pairs every central return with flank medians within 1.5 m of the same along-line position. This reuses observations. Blanks indicate insufficient coverage. The middle segment was chosen after inspecting the pooled profile, which limits interpretation. Elevation here is in IGN69. Site pins are approximate published references and do not represent underwater tracks.

[Report](../../ARCS.md) · [Credits](../../NOTICE.md)
