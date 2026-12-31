# Texture checks in Blender 5.2.2

**English** · [简体中文](results.zh.md)

**Can I reuse this texture on the original mesh?** Check the UV layout and triangle correspondence first. The exported case has eight fewer triangles, even though its overall dimensions match. Use a copy of the textured mesh for the initial review.

| Question | Evidence | Next check |
| --- | --- | --- |
| Did both files reach the generation tool? | The [web draft](attachment-check.json) stopped before sending. The actual run used Tripo Studio MCP in Codex. | Verify the model and reference inputs in your connected agent. |
| Is the surface fully textured? | Valid UV area was 99.992%. | Rotate the case and inspect the [underside and handle](locations.jpg). |
| Does it include full PBR? | The output has one base color image. | Inspect material bindings before relying on a normal map. |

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

## glTF validation

The [initial export](https://github.com/TripoGrowthLab/reference-texture-leather-skill/blob/2509d95e99e1c8dcda4b7c8a6930d7df32bb4ea7/examples/textured.glb) contained two zero-length tangents. It had only a base color texture. The checked-in sample removes that unused channel. We compared the positions, normals, UVs, triangle indices and PNG with the original byte for byte. Run the [repacker](../scripts/prepare_case.py) only on this exact export. A normal-mapped model needs a separate review of its tangent basis.

```sh
python3 scripts/prepare_case.py original-case.glb new-case.glb
```

Khronos glTF Validator 2.0.0-dev.3.10 reported zero errors and zero warnings on the repacked GLB.

| File | SHA-256 |
| --- | --- |
| Original | `6ca65e61da6a8cbb71f5d693d5f4b8f532b2c812c6503485c51255cef8bfe215` |
| Repacked | `dccb2d89730267dbad46dd55514b5a37792d299eb50fb174b083796fd33fa97e` |
