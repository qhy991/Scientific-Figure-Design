# Reference-guided editable redraw

Use this reference when a PNG, JPEG, WebP, previous export, screenshot, or
generated concept image guides a new editable figure.

## 1. Declare what the reference controls

Choose one fidelity target before drawing:

| Target | The reference controls | Allowed changes |
| --- | --- | --- |
| `facsimile` | canvas, geometry, module scale, silhouettes, color roles, and routing | only corrections explicitly required by the user or scientific source |
| `structure` | composition, reading order, topology, major regions, and visual density | publication cleanup, editable text, palette normalization, and simpler non-semantic details |
| `concept` | visual metaphor and broad grouping | new topology and layout when the scientific claim requires them |

Do not run a permissive profile and describe the result as a faithful trace.
Do not optimize pixel similarity to generated pseudo-text, an incorrect
formula, an invented chart, or a scientifically wrong connector.
In `structure` mode, document intentional palette normalization under
`correct` or `preserve`. Color-sensitive scores remain useful diagnostics, but
do not revert a justified publication palette merely to improve them; record a
scoped human waiver if that intentional change is the only failed gate.

Complete `reference_guided_redraw` in the Figure Contract. Record:

- source image and authority;
- selected fidelity target;
- original pixel dimensions and target paper dimensions;
- major regions in reading order;
- features to preserve, correct, simplify, or omit;
- authoritative text inventory;
- quantitative comparison profile and any human-reviewed waiver.

Text authority, from strongest to weakest, is:

1. user-supplied manuscript terms, formulas, numbers, and labels;
2. source data, code, and an existing editable figure;
3. an approved caption or figure specification;
4. visible raster text;
5. generated or unreadable pseudo-text.

Never silently promote item 5 into scientific content.

## 2. Extract a geometry map

Inspect the image and write a region map before editing Draw.io:

```json
{
  "coordinate_space": "normalized-content",
  "regions": [
    {"name": "input", "bbox": [0.00, 0.10, 0.20, 0.75]},
    {"name": "method", "bbox": [0.25, 0.05, 0.50, 0.85]},
    {"name": "evidence", "bbox": [0.80, 0.10, 0.20, 0.75]}
  ]
}
```

`normalized-content` uses `[x, y, width, height]` in the cropped content box,
with values normally between 0 and 1. The comparison tool also accepts
`reference-pixels` for boxes measured in the original raster.

Preserve geometry in this order unless the contract says otherwise:

1. reading path and topology;
2. major region positions and relative size;
3. gutters, alignment lines, and panel boundaries;
4. repeated motif count and spacing;
5. label baselines and connector lanes;
6. semantic color roles;
7. fine decoration.

Use one scale transform from reference coordinates to the Draw.io canvas when
possible. Snap major geometry to a coarse grid only after the transformed
positions are recorded.

## 3. Rebuild semantics, not raster artifacts

Keep the reference bitmap outside the final Draw.io scene graph. Recreate:

- containers, cards, axes, tiles, and abstract topology with native Draw.io
  geometry;
- labels and formulas as editable text;
- recurring method and status colors from the frozen paper palette;
- recognizable vector objects with a licensed catalog icon or an original SVG.

Choose a native composite glyph when a small group of editable primitives
communicates more than a generic icon. Good candidates include a matrix, tensor
stack, cell with nucleus, sample cohort, real mini-chart, or network layer.
Most glyphs should need about 3–12 primitives. Use a vetted SVG when silhouette
recognition would otherwise require many shapes. Do not show both versions for
the same entity without a comparison purpose.

Chart-like miniatures require a real metric or declared qualitative encoding.
Never invent bar heights merely to make a process box look scientific.

## 4. Engineer connectors after geometry

Create protected zones for text, formulas, matrices, legends, and module
headers. Route connectors through reserved whitespace:

1. direct route;
2. one-bend orthogonal route;
3. two-waypoint obstacle detour;
4. more waypoints only with a named obstacle and documented reason.

Remove collinear waypoints and segments shorter than the routing policy in
`assets/academic-style.yaml`. The strict Draw.io validator reports excessive
waypoints, micro-segments, and explicit routes that cross semantic nodes.

## 5. Export and run the reference audit

Export a fresh PNG at the declared publication width, then run:

```bash
python3 scripts/compare_reference_render.py \
  reference.png figure.png \
  --fidelity structure \
  --regions-json regions.json \
  --out-dir reference-audit \
  --fail-on-difference
```

The audit writes:

- `reference-audit.json`;
- `tiles.csv`;
- optional `regions.csv`;
- `difference.png`;
- `occupancy.png`;
- `montage.png`.

Interpret metrics together:

- `mae` and `rmse`: color and intensity disagreement;
- `luminance_similarity`: broad structural similarity;
- `foreground_iou`: occupied-shape overlap;
- `edge_iou`: outline and connector overlap;
- `content_aspect_delta`: content-shape mismatch;
- `content_fraction_delta`: relative visual-density mismatch;
- `canvas_margin_delta`: placement and margin mismatch;
- `worst_tile_mae`: largest local disagreement.

These metrics do not establish scientific correctness. A score cannot verify a
formula, causal arrow, label, or data value. Inspect the artifacts and the
authoritative text inventory after every automated pass.

## 6. Iterate by the largest explainable failure

Fix in this order:

1. wrong canvas, content bounds, or major region geometry;
2. missing or displaced scientific entities;
3. wrong topology or connectors;
4. weak silhouettes and repeated-motif spacing;
5. label baselines, truncation, and formula rendering;
6. palette and small decorative differences.

Continue while a concrete edit improves the selected fidelity target. Stop
when the profile passes, the user explicitly changes the target, or a real
blocker remains. A documented exception is not an automatic pass: record the
failed metric and obtain a scoped human waiver.

Run the normal publication gates after the reference audit. A close trace can
still fail final-size typography, accessibility, vector safety, paper-palette,
or five-second communication checks.
