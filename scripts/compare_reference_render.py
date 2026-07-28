#!/usr/bin/env python3
"""Audit an exported figure against a raster composition reference.

The comparison is intentionally diagnostic. It aligns the two content regions,
then reports global, local, occupancy, edge, and canvas-geometry differences.
Use the fidelity profile selected in the Figure Contract; do not treat a
concept-only reference as a facsimile target.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
except ImportError as exc:  # pragma: no cover - exercised by installation use
    raise SystemExit(
        "Pillow is required: python3 -m pip install Pillow"
    ) from exc


@dataclass(frozen=True)
class FidelityProfile:
    max_mae: float
    max_rmse: float
    min_luminance_similarity: float
    min_foreground_iou: float
    min_edge_iou: float
    max_content_aspect_delta: float
    max_content_fraction_delta: float
    max_canvas_margin_delta: float
    max_worst_tile_mae: float


PROFILES = {
    "facsimile": FidelityProfile(
        max_mae=12.0,
        max_rmse=25.0,
        min_luminance_similarity=0.94,
        min_foreground_iou=0.88,
        min_edge_iou=0.60,
        max_content_aspect_delta=0.035,
        max_content_fraction_delta=0.10,
        max_canvas_margin_delta=0.035,
        max_worst_tile_mae=42.0,
    ),
    "structure": FidelityProfile(
        max_mae=32.0,
        max_rmse=62.0,
        min_luminance_similarity=0.74,
        min_foreground_iou=0.56,
        min_edge_iou=0.24,
        max_content_aspect_delta=0.12,
        max_content_fraction_delta=0.28,
        max_canvas_margin_delta=0.12,
        max_worst_tile_mae=95.0,
    ),
    "concept": FidelityProfile(
        max_mae=52.0,
        max_rmse=88.0,
        min_luminance_similarity=0.50,
        min_foreground_iou=0.34,
        min_edge_iou=0.10,
        max_content_aspect_delta=0.24,
        max_content_fraction_delta=0.48,
        max_canvas_margin_delta=0.24,
        max_worst_tile_mae=145.0,
    ),
}


def flatten_on_white(path: Path) -> Image.Image:
    with Image.open(path) as opened:
        rgba = opened.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        canvas.alpha_composite(rgba)
        return canvas.convert("RGB")


def content_bbox(
    image: Image.Image,
    threshold: int,
    padding: int,
) -> tuple[int, int, int, int]:
    white = Image.new("RGB", image.size, "white")
    difference = ImageChops.difference(image, white).convert("L")
    mask = difference.point(lambda value: 255 if value > threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        return (0, 0, image.width, image.height)
    left, top, right, bottom = bbox
    return (
        max(0, left - padding),
        max(0, top - padding),
        min(image.width, right + padding),
        min(image.height, bottom + padding),
    )


def resize_to(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    if image.size == size:
        return image.copy()
    return image.resize(size, Image.Resampling.LANCZOS)


def pixels(image: Image.Image) -> list[tuple[int, int, int]]:
    rgb = image.convert("RGB")
    getter = getattr(rgb, "get_flattened_data", rgb.getdata)
    return list(getter())


def scalar_values(image: Image.Image) -> list[int]:
    getter = getattr(image, "get_flattened_data", image.getdata)
    return list(getter())


def mean_error(
    reference: Image.Image,
    candidate: Image.Image,
) -> tuple[float, float]:
    absolute_sum = 0.0
    squared_sum = 0.0
    count = reference.width * reference.height * 3
    for reference_pixel, candidate_pixel in zip(
        pixels(reference),
        pixels(candidate),
        strict=True,
    ):
        for reference_channel, candidate_channel in zip(
            reference_pixel,
            candidate_pixel,
            strict=True,
        ):
            difference = reference_channel - candidate_channel
            absolute_sum += abs(difference)
            squared_sum += difference * difference
    return absolute_sum / count, math.sqrt(squared_sum / count)


def luminance_similarity(
    reference: Image.Image,
    candidate: Image.Image,
) -> float:
    reference_values = scalar_values(ImageOps.grayscale(reference))
    candidate_values = scalar_values(ImageOps.grayscale(candidate))
    count = len(reference_values)
    if count == 0:
        return 1.0
    reference_mean = sum(reference_values) / count
    candidate_mean = sum(candidate_values) / count
    reference_variance = sum(
        (value - reference_mean) ** 2 for value in reference_values
    ) / count
    candidate_variance = sum(
        (value - candidate_mean) ** 2 for value in candidate_values
    ) / count
    covariance = sum(
        (reference_value - reference_mean)
        * (candidate_value - candidate_mean)
        for reference_value, candidate_value in zip(
            reference_values,
            candidate_values,
            strict=True,
        )
    ) / count
    luminance_constant = (0.01 * 255) ** 2
    contrast_constant = (0.03 * 255) ** 2
    numerator = (
        (2 * reference_mean * candidate_mean + luminance_constant)
        * (2 * covariance + contrast_constant)
    )
    denominator = (
        (reference_mean**2 + candidate_mean**2 + luminance_constant)
        * (
            reference_variance
            + candidate_variance
            + contrast_constant
        )
    )
    return numerator / denominator if denominator else 1.0


def foreground_flags(
    image: Image.Image,
    threshold: int,
) -> list[bool]:
    return [
        max(255 - red, 255 - green, 255 - blue) > threshold
        for red, green, blue in pixels(image)
    ]


def edge_flags(image: Image.Image, threshold: int) -> list[bool]:
    edges = ImageOps.grayscale(image).filter(ImageFilter.FIND_EDGES)
    return [value > threshold for value in scalar_values(edges)]


def intersection_over_union(
    reference_flags: list[bool],
    candidate_flags: list[bool],
) -> float:
    intersection = 0
    union = 0
    for reference_value, candidate_value in zip(
        reference_flags,
        candidate_flags,
        strict=True,
    ):
        intersection += reference_value and candidate_value
        union += reference_value or candidate_value
    return intersection / union if union else 1.0


def image_metrics(
    reference: Image.Image,
    candidate: Image.Image,
    *,
    foreground_threshold: int,
    edge_threshold: int,
) -> dict[str, float]:
    mae, rmse = mean_error(reference, candidate)
    return {
        "mae": mae,
        "rmse": rmse,
        "luminance_similarity": luminance_similarity(
            reference,
            candidate,
        ),
        "foreground_iou": intersection_over_union(
            foreground_flags(reference, foreground_threshold),
            foreground_flags(candidate, foreground_threshold),
        ),
        "edge_iou": intersection_over_union(
            edge_flags(reference, edge_threshold),
            edge_flags(candidate, edge_threshold),
        ),
    }


def geometry_metrics(
    reference: Image.Image,
    candidate: Image.Image,
    reference_bbox: tuple[int, int, int, int],
    candidate_bbox: tuple[int, int, int, int],
) -> dict[str, Any]:
    def normalized_geometry(
        image: Image.Image,
        bbox: tuple[int, int, int, int],
    ) -> tuple[float, float, list[float]]:
        left, top, right, bottom = bbox
        width = max(right - left, 1)
        height = max(bottom - top, 1)
        content_fraction = width * height / (image.width * image.height)
        margins = [
            left / image.width,
            top / image.height,
            (image.width - right) / image.width,
            (image.height - bottom) / image.height,
        ]
        return width / height, content_fraction, margins

    reference_aspect, reference_fraction, reference_margins = (
        normalized_geometry(reference, reference_bbox)
    )
    candidate_aspect, candidate_fraction, candidate_margins = (
        normalized_geometry(candidate, candidate_bbox)
    )
    aspect_delta = abs(
        math.log(reference_aspect / max(candidate_aspect, 1e-12))
    )
    return {
        "reference_size": list(reference.size),
        "candidate_size": list(candidate.size),
        "reference_content_bbox": list(reference_bbox),
        "candidate_content_bbox": list(candidate_bbox),
        "content_aspect_delta": aspect_delta,
        "content_fraction_delta": abs(
            reference_fraction - candidate_fraction
        ),
        "canvas_margin_delta": max(
            abs(reference_value - candidate_value)
            for reference_value, candidate_value in zip(
                reference_margins,
                candidate_margins,
                strict=True,
            )
        ),
    }


def parse_grid(value: str) -> tuple[int, int]:
    try:
        columns_text, rows_text = value.casefold().split("x", 1)
        columns, rows = int(columns_text), int(rows_text)
    except (ValueError, AttributeError) as exc:
        raise argparse.ArgumentTypeError(
            "grid must use positive COLSxROWS integers"
        ) from exc
    if columns <= 0 or rows <= 0:
        raise argparse.ArgumentTypeError(
            "grid must use positive COLSxROWS integers"
        )
    return columns, rows


def tile_metrics(
    reference: Image.Image,
    candidate: Image.Image,
    grid: tuple[int, int],
    *,
    foreground_threshold: int,
) -> list[dict[str, Any]]:
    columns, rows = grid
    output: list[dict[str, Any]] = []
    for row in range(rows):
        for column in range(columns):
            left = round(column * reference.width / columns)
            right = round((column + 1) * reference.width / columns)
            top = round(row * reference.height / rows)
            bottom = round((row + 1) * reference.height / rows)
            bbox = (left, top, right, bottom)
            reference_tile = reference.crop(bbox)
            candidate_tile = candidate.crop(bbox)
            mae, rmse = mean_error(reference_tile, candidate_tile)
            occupancy_iou = intersection_over_union(
                foreground_flags(
                    reference_tile,
                    foreground_threshold,
                ),
                foreground_flags(
                    candidate_tile,
                    foreground_threshold,
                ),
            )
            output.append(
                {
                    "row": row,
                    "column": column,
                    "x": left,
                    "y": top,
                    "width": right - left,
                    "height": bottom - top,
                    "mae": mae,
                    "rmse": rmse,
                    "foreground_iou": occupancy_iou,
                }
            )
    return sorted(output, key=lambda item: item["mae"], reverse=True)


def read_regions(
    path: Path | None,
    reference_bbox: tuple[int, int, int, int],
    aligned_size: tuple[int, int],
) -> list[dict[str, Any]]:
    if path is None:
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        coordinate_space = "normalized-content"
        regions = payload
    elif isinstance(payload, dict):
        coordinate_space = payload.get(
            "coordinate_space",
            "normalized-content",
        )
        regions = payload.get("regions")
    else:
        raise ValueError("regions JSON must be a list or object")
    if coordinate_space not in {
        "normalized-content",
        "reference-pixels",
    }:
        raise ValueError(
            "coordinate_space must be normalized-content or reference-pixels"
        )
    if not isinstance(regions, list):
        raise ValueError("regions JSON requires a regions list")

    content_left, content_top, content_right, content_bottom = reference_bbox
    content_width = max(content_right - content_left, 1)
    content_height = max(content_bottom - content_top, 1)
    aligned_width, aligned_height = aligned_size
    output: list[dict[str, Any]] = []
    for index, region in enumerate(regions):
        if not isinstance(region, dict):
            raise ValueError(f"region {index + 1} must be an object")
        bbox = region.get("bbox")
        if not isinstance(bbox, list) or len(bbox) != 4:
            raise ValueError(
                f"region {index + 1} requires bbox [x, y, width, height]"
            )
        x, y, width, height = (float(value) for value in bbox)
        if coordinate_space == "reference-pixels":
            x = (x - content_left) / content_width
            y = (y - content_top) / content_height
            width /= content_width
            height /= content_height
        left = max(0, min(aligned_width, round(x * aligned_width)))
        top = max(0, min(aligned_height, round(y * aligned_height)))
        right = max(
            left,
            min(aligned_width, round((x + width) * aligned_width)),
        )
        bottom = max(
            top,
            min(aligned_height, round((y + height) * aligned_height)),
        )
        if right <= left or bottom <= top:
            raise ValueError(
                f"region {index + 1} has an empty or out-of-range bbox"
            )
        output.append(
            {
                "name": str(region.get("name", f"region-{index + 1}")),
                "bbox": [left, top, right, bottom],
            }
        )
    return output


def region_metrics(
    reference: Image.Image,
    candidate: Image.Image,
    regions: list[dict[str, Any]],
    *,
    foreground_threshold: int,
    edge_threshold: int,
) -> list[dict[str, Any]]:
    output = []
    for region in regions:
        bbox = tuple(region["bbox"])
        metrics = image_metrics(
            reference.crop(bbox),
            candidate.crop(bbox),
            foreground_threshold=foreground_threshold,
            edge_threshold=edge_threshold,
        )
        output.append(
            {
                "name": region["name"],
                "x": bbox[0],
                "y": bbox[1],
                "width": bbox[2] - bbox[0],
                "height": bbox[3] - bbox[1],
                **metrics,
            }
        )
    return sorted(output, key=lambda item: item["mae"], reverse=True)


def evaluate(
    metrics: dict[str, float],
    profile: FidelityProfile,
) -> list[str]:
    limits = [
        ("mae", profile.max_mae, "maximum"),
        ("rmse", profile.max_rmse, "maximum"),
        (
            "luminance_similarity",
            profile.min_luminance_similarity,
            "minimum",
        ),
        ("foreground_iou", profile.min_foreground_iou, "minimum"),
        ("edge_iou", profile.min_edge_iou, "minimum"),
        (
            "content_aspect_delta",
            profile.max_content_aspect_delta,
            "maximum",
        ),
        (
            "content_fraction_delta",
            profile.max_content_fraction_delta,
            "maximum",
        ),
        (
            "canvas_margin_delta",
            profile.max_canvas_margin_delta,
            "maximum",
        ),
        (
            "worst_tile_mae",
            profile.max_worst_tile_mae,
            "maximum",
        ),
    ]
    failures = []
    for metric_name, threshold, direction in limits:
        value = float(metrics[metric_name])
        failed = value > threshold if direction == "maximum" else value < threshold
        if failed:
            operator = ">" if direction == "maximum" else "<"
            failures.append(
                f"{metric_name}={value:.4f} {operator} {threshold:.4f}"
            )
    return failures


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_visuals(
    reference: Image.Image,
    candidate: Image.Image,
    tiles: list[dict[str, Any]],
    output_dir: Path,
    foreground_threshold: int,
) -> dict[str, str]:
    difference = ImageChops.difference(reference, candidate)
    enhanced = ImageOps.autocontrast(ImageOps.grayscale(difference))
    heatmap = ImageOps.colorize(
        enhanced,
        black="#FFFFFF",
        mid="#F59E0B",
        white="#B91C1C",
    )
    difference_path = output_dir / "difference.png"
    heatmap.save(difference_path)

    reference_flags = foreground_flags(reference, foreground_threshold)
    candidate_flags = foreground_flags(candidate, foreground_threshold)
    occupancy = Image.new("RGB", reference.size, "white")
    occupancy_pixels = occupancy.load()
    for index, (reference_value, candidate_value) in enumerate(
        zip(reference_flags, candidate_flags, strict=True)
    ):
        x = index % reference.width
        y = index // reference.width
        if reference_value and candidate_value:
            occupancy_pixels[x, y] = (55, 65, 81)
        elif reference_value:
            occupancy_pixels[x, y] = (185, 28, 28)
        elif candidate_value:
            occupancy_pixels[x, y] = (8, 145, 178)
    occupancy_draw = ImageDraw.Draw(occupancy)
    for tile in tiles[:8]:
        occupancy_draw.rectangle(
            (
                tile["x"],
                tile["y"],
                tile["x"] + tile["width"],
                tile["y"] + tile["height"],
            ),
            outline="#F59E0B",
            width=2,
        )
    occupancy_path = output_dir / "occupancy.png"
    occupancy.save(occupancy_path)

    gap = 24
    header = 24
    montage = Image.new(
        "RGB",
        (reference.width * 2 + gap, reference.height + header),
        "white",
    )
    montage.paste(reference, (0, header))
    montage.paste(candidate, (reference.width + gap, header))
    montage_draw = ImageDraw.Draw(montage)
    montage_draw.text((4, 4), "Reference", fill="#172033")
    montage_draw.text(
        (reference.width + gap + 4, 4),
        "Candidate",
        fill="#172033",
    )
    montage_path = output_dir / "montage.png"
    montage.save(montage_path)

    return {
        "difference": difference_path.name,
        "occupancy": occupancy_path.name,
        "montage": montage_path.name,
    }


def compare(
    reference_path: Path,
    candidate_path: Path,
    *,
    fidelity: str,
    output_dir: Path,
    grid: tuple[int, int],
    foreground_threshold: int,
    edge_threshold: int,
    content_padding: int,
    regions_path: Path | None = None,
) -> dict[str, Any]:
    reference = flatten_on_white(reference_path)
    candidate = flatten_on_white(candidate_path)
    reference_bbox = content_bbox(
        reference,
        foreground_threshold,
        content_padding,
    )
    candidate_bbox = content_bbox(
        candidate,
        foreground_threshold,
        content_padding,
    )
    aligned_reference = reference.crop(reference_bbox)
    aligned_candidate = resize_to(
        candidate.crop(candidate_bbox),
        aligned_reference.size,
    )

    metrics = geometry_metrics(
        reference,
        candidate,
        reference_bbox,
        candidate_bbox,
    )
    metrics.update(
        image_metrics(
            aligned_reference,
            aligned_candidate,
            foreground_threshold=foreground_threshold,
            edge_threshold=edge_threshold,
        )
    )
    tiles = tile_metrics(
        aligned_reference,
        aligned_candidate,
        grid,
        foreground_threshold=foreground_threshold,
    )
    metrics["worst_tile_mae"] = tiles[0]["mae"] if tiles else 0.0
    regions = read_regions(
        regions_path,
        reference_bbox,
        aligned_reference.size,
    )
    region_rows = region_metrics(
        aligned_reference,
        aligned_candidate,
        regions,
        foreground_threshold=foreground_threshold,
        edge_threshold=edge_threshold,
    )

    profile = PROFILES[fidelity]
    failures = evaluate(metrics, profile)
    output_dir.mkdir(parents=True, exist_ok=True)
    artifacts = write_visuals(
        aligned_reference,
        aligned_candidate,
        tiles,
        output_dir,
        foreground_threshold,
    )
    write_csv(output_dir / "tiles.csv", tiles)
    write_csv(output_dir / "regions.csv", region_rows)
    report = {
        "schema_version": 1,
        "fidelity": fidelity,
        "passed": not failures,
        "thresholds": asdict(profile),
        "failures": failures,
        "inputs": {
            "reference": str(reference_path),
            "candidate": str(candidate_path),
            "regions": str(regions_path) if regions_path else None,
        },
        "metrics": metrics,
        "worst_regions": region_rows[:10],
        "artifacts": artifacts,
        "limitations": [
            "Scores are diagnostic and do not verify scientific correctness.",
            "Text accuracy requires a separate authoritative text inventory.",
            "Content alignment can hide small internal translations; inspect "
            "canvas_margin_delta and the montage.",
        ],
    }
    (output_dir / "reference-audit.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument(
        "--fidelity",
        choices=sorted(PROFILES),
        default="structure",
    )
    parser.add_argument("--out-dir", type=Path)
    parser.add_argument("--grid", type=parse_grid, default=(8, 4))
    parser.add_argument("--foreground-threshold", type=int, default=18)
    parser.add_argument("--edge-threshold", type=int, default=60)
    parser.add_argument("--content-padding", type=int, default=8)
    parser.add_argument("--regions-json", type=Path)
    parser.add_argument(
        "--fail-on-difference",
        action="store_true",
        help="Return exit status 1 when the selected fidelity profile fails.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_dir = args.out_dir or (
        args.candidate.parent / f"{args.candidate.stem}-reference-audit"
    )
    try:
        report = compare(
            args.reference,
            args.candidate,
            fidelity=args.fidelity,
            output_dir=output_dir,
            grid=args.grid,
            foreground_threshold=args.foreground_threshold,
            edge_threshold=args.edge_threshold,
            content_padding=args.content_padding,
            regions_path=args.regions_json,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print(
        json.dumps(
            {
                "passed": report["passed"],
                "fidelity": report["fidelity"],
                "failures": report["failures"],
                "report": str(output_dir / "reference-audit.json"),
            },
            indent=2,
        )
    )
    if args.fail_on_difference and not report["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
