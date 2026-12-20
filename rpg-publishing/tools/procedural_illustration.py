"""Small deterministic primitives for source-independent procedural illustrations."""
from __future__ import annotations

import random


def seeded_points(width: float, height: float, count: int, seed: int) -> list[tuple[float, float, float]]:
    """Return stable point positions and radii for stipple, stars or texture layers."""
    if width <= 0 or height <= 0 or count < 0:
        raise ValueError("positive dimensions and non-negative count are required")
    generator = random.Random(seed)
    return [
        (round(generator.uniform(0, width), 3),
         round(generator.uniform(0, height), 3),
         round(generator.choice((.5, .75, 1.0, 1.25)), 3))
        for _ in range(count)
    ]


def svg_stipple(width: float, height: float, count: int, seed: int,
                color: str = "#111111") -> str:
    points = seeded_points(width, height, count, seed)
    circles = "".join(
        f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'
        for x, y, radius in points
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
        f'height="{height}" viewBox="0 0 {width} {height}">{circles}</svg>'
    )
