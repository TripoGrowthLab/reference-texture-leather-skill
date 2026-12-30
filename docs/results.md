# Texture checks in Blender 5.2.2

## What counts as useful UV coverage

The case has one 2,048 × 2,048 color map. The source and output have the same axis-aligned dimensions within the recorded precision. The input has 210,644 triangles and the export has 210,636. Do not assume that vertex indices, skin weights or topology survived.

The test weights triangles by their actual 3D area. It excludes UV triangles with area at most 1e-12 and those outside the first UV tile, allowing 1e-5 rounding. We found 1,232 collapsed UV triangles and zero outside the tile. The remaining triangles cover 99.992% of the surface. The threshold is 99.5%. This is not UV island packing efficiency or an overlap test.

## Inspect the cuts

Matching vertex positions to one millionth of the longest dimension identifies two-sided edges even when UVs split a vertex. The check found 8,356 paired cuts with distinct UV endpoints. It samples just inside the two sides of each midpoint and takes the mean absolute sRGB channel difference. Of the cuts, 7,216 had a warm brown on both sides. Their 95th percentile was 0.0884 on a 0–1 scale.

The brown filter reduces false alarms at the hardware. A material edge can still score highly. Inspect the [eight ranked locations](locations.jpg) and compare with the [underside and edges in Blender](../scripts/markers.py). Some points are hidden from a fixed camera. Disable the collection to see the original.

## Intentional failure

The control flattens the first group of UV triangles covering at least one tenth of the 3D area, in memory only. Valid surface drops to 89.989% and the script returns a nonzero status. Passing the untouched white file as the output also fails because it lacks an active UV set.

[Front](front.jpg) · [Back](back.jpg) · [Recorded output](sample.json) · [Negative control](control.json) · [Check script](../scripts/check.py)

## Execution boundary

The cloud run used the actual GLB and reference image via Tripo Studio MCP in Codex. The web attachment test did not submit a ChatGPT message. The renders use the output mesh with the same camera elevation and opposite azimuths. Only the base color map was present. A separate PBR attempt on the reference-textured asset failed. The task result gave no cause.
