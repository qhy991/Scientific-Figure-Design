#!/usr/bin/env python3
"""Regression tests for reference-guided render comparison."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

SKILL_ROOT = Path(__file__).resolve().parent.parent
COMPARATOR_PATH = SKILL_ROOT / "scripts/compare_reference_render.py"


def load_comparator():
    spec = importlib.util.spec_from_file_location(
        "scientific_figure_reference_comparator",
        COMPARATOR_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot import compare_reference_render.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


COMPARATOR = load_comparator()


class ReferenceComparisonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.workspace = Path(self.temporary.name)
        self.reference = self.workspace / "reference.png"
        self.candidate = self.workspace / "candidate.png"
        image = Image.new("RGB", (240, 120), "white")
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle(
            (30, 28, 95, 92),
            radius=8,
            fill="#DBEAFE",
            outline="#2563EB",
            width=3,
        )
        draw.line((95, 60, 145, 60), fill="#172033", width=3)
        draw.polygon(
            ((145, 60), (136, 54), (136, 66)),
            fill="#172033",
        )
        draw.rounded_rectangle(
            (145, 28, 210, 92),
            radius=8,
            fill="#DCFCE7",
            outline="#15803D",
            width=3,
        )
        image.save(self.reference)
        image.save(self.candidate)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def test_identical_render_passes_and_writes_audit_bundle(self) -> None:
        output_dir = self.workspace / "audit"
        report = COMPARATOR.compare(
            self.reference,
            self.candidate,
            fidelity="facsimile",
            output_dir=output_dir,
            grid=(4, 2),
            foreground_threshold=18,
            edge_threshold=60,
            content_padding=4,
        )
        self.assertTrue(report["passed"])
        self.assertEqual(report["metrics"]["mae"], 0.0)
        for filename in (
            "reference-audit.json",
            "tiles.csv",
            "difference.png",
            "occupancy.png",
            "montage.png",
        ):
            self.assertTrue((output_dir / filename).is_file(), filename)

    def test_canvas_translation_fails_facsimile_geometry_gate(self) -> None:
        shifted = Image.new("RGB", (240, 120), "white")
        source = Image.open(self.reference)
        shifted.paste(source.crop((20, 20, 220, 100)), (0, 20))
        shifted.save(self.candidate)
        report = COMPARATOR.compare(
            self.reference,
            self.candidate,
            fidelity="facsimile",
            output_dir=self.workspace / "shifted-audit",
            grid=(4, 2),
            foreground_threshold=18,
            edge_threshold=60,
            content_padding=4,
        )
        self.assertFalse(report["passed"])
        self.assertTrue(
            any(
                "canvas_margin_delta" in failure
                for failure in report["failures"]
            )
        )

    def test_named_regions_identify_the_changed_module(self) -> None:
        changed = Image.open(self.candidate)
        draw = ImageDraw.Draw(changed)
        draw.rectangle((145, 28, 210, 92), fill="#FFFFFF")
        changed.save(self.candidate)
        regions = self.workspace / "regions.json"
        regions.write_text(
            json.dumps(
                {
                    "coordinate_space": "normalized-content",
                    "regions": [
                        {
                            "name": "input",
                            "bbox": [0.0, 0.0, 0.45, 1.0],
                        },
                        {
                            "name": "output",
                            "bbox": [0.55, 0.0, 0.45, 1.0],
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        report = COMPARATOR.compare(
            self.reference,
            self.candidate,
            fidelity="structure",
            output_dir=self.workspace / "region-audit",
            grid=(4, 2),
            foreground_threshold=18,
            edge_threshold=60,
            content_padding=4,
            regions_path=regions,
        )
        self.assertEqual(report["worst_regions"][0]["name"], "output")
        self.assertTrue((self.workspace / "region-audit/regions.csv").is_file())

    def test_cli_can_fail_the_quality_gate(self) -> None:
        Image.new("RGB", (240, 120), "#172033").save(self.candidate)
        result = subprocess.run(
            [
                sys.executable,
                str(COMPARATOR_PATH),
                str(self.reference),
                str(self.candidate),
                "--fidelity",
                "facsimile",
                "--out-dir",
                str(self.workspace / "cli-audit"),
                "--fail-on-difference",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1, result.stderr + result.stdout)


if __name__ == "__main__":
    unittest.main()
