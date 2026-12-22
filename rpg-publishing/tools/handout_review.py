"""Text and graphical spoiler checks for player-facing handout assets.

The map review looks only at the referee-only locations it is given. Flags are
prompts for a reviewer, not proof: a map passes when every location has a
"pass" verdict, with a reason wherever a flag was raised.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

INK_THRESHOLD = 24


def forbidden_terms(text: str, terms) -> list[str]:
    lowered = text.casefold()
    return sorted({term for term in terms if term.casefold() in lowered})


def _ink_mask(image: Image.Image) -> Image.Image:
    """White where a pixel differs from the map's most common color."""
    colors = image.getcolors(image.width * image.height)
    background = max(colors)[1]
    difference = ImageChops.difference(image, Image.new("RGB", image.size, background))
    red, green, blue = difference.split()
    strongest = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    return strongest.point(lambda value: 255 if value > INK_THRESHOLD else 0)


def _fraction(mask: Image.Image) -> float:
    return ImageStat.Stat(mask).mean[0] / 255


def _color_counts(image: Image.Image) -> Counter:
    counts = Counter()
    for count, color in image.getcolors(image.width * image.height):
        counts[tuple(channel // 16 for channel in color)] += count
    return counts


def _around(box, size) -> tuple[int, int, int, int]:
    margin = max(box[2] - box[0], box[3] - box[1])
    return (max(0, box[0] - margin), max(0, box[1] - margin),
            min(size[0], box[2] + margin), min(size[1], box[3] + margin))


def _flags(player, referee, player_ink, referee_ink, all_colors, box) -> list[str]:
    flags = []
    inside = player_ink.crop(box)
    ink = _fraction(inside)

    referee_part = referee_ink.crop(box)
    difference = ImageChops.difference(player.crop(box), referee.crop(box)).convert("L")
    same = difference.point(lambda value: 255 if value <= 4 else 0)
    referee_fraction = _fraction(referee_part)
    if referee_fraction > .02:
        copied = _fraction(ImageChops.multiply(same, referee_part)) / referee_fraction
        if copied > .5:
            flags.append("copied artwork")

    outer = _around(box, player.size)
    area = (box[2] - box[0]) * (box[3] - box[1])
    outer_area = (outer[2] - outer[0]) * (outer[3] - outer[1])
    if outer_area > area:
        ring = (_fraction(player_ink.crop(outer)) * outer_area - ink * area) / (outer_area - area)
        if ring > .2 and ink < ring / 2:
            flags.append("gap")

    local = _color_counts(player.crop(box))
    if any(count > .05 * area and all_colors[color] - count < count
           for color, count in local.items()):
        flags.append("unusual color")
    return flags


def review_player_map(player, referee, locations) -> dict:
    """Review each referee-only location: name, box, and optional verdict and reason.

    Boxes are pixel (left, top, right, bottom) on two maps of equal size.
    Draw each box tightly around the referee symbol and marker: extra terrain
    inside the box can mask a gap.
    """
    with Image.open(player) as image:
        player_image = image.convert("RGB")
    with Image.open(referee) as image:
        referee_image = image.convert("RGB")
    if player_image.size != referee_image.size:
        raise ValueError("Player and referee maps must be rendered at the same size")
    if not locations:
        raise ValueError("List at least one referee-only location")
    player_ink, referee_ink = _ink_mask(player_image), _ink_mask(referee_image)
    all_colors = _color_counts(player_image)
    width, height = player_image.size
    results = []
    for location in locations:
        left, top, right, bottom = box = tuple(location["box"])
        if not (0 <= left < right <= width and 0 <= top < bottom <= height):
            raise ValueError(f"Location box is outside the map: {location['name']}")
        flags = _flags(player_image, referee_image, player_ink, referee_ink, all_colors, box)
        verdict = location.get("verdict", "")
        reason = str(location.get("reason", "")).strip()
        results.append({"name": location["name"], "box": list(box), "flags": flags,
                        "verdict": verdict, "reason": reason,
                        "passed": verdict == "pass" and (not flags or bool(reason))})
    return {"passed": all(result["passed"] for result in results), "locations": results}


def comparison_sheet(player, referee, locations, output, tile: int = 400) -> None:
    """Write one row per location: referee crop on the left, player on the right."""
    sheet = Image.new("RGB", (tile * 2 + 10, (tile + 10) * len(locations)), "white")
    for column, path in enumerate((referee, player)):
        with Image.open(path) as image:
            source = image.convert("RGB")
        for row, location in enumerate(locations):
            crop = source.crop(_around(tuple(location["box"]), source.size))
            scale = tile / max(crop.size)
            crop = crop.resize([max(1, round(side * scale)) for side in crop.size])
            sheet.paste(crop, (column * (tile + 10), row * (tile + 10)))
    sheet.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description="Review secret locations on a player map")
    parser.add_argument("player")
    parser.add_argument("referee")
    parser.add_argument("locations", help="JSON list of name, box, verdict and reason")
    parser.add_argument("--sheet", help="write side-by-side crops to this PNG")
    arguments = parser.parse_args()
    locations = json.loads(Path(arguments.locations).read_text(encoding="utf-8"))
    report = review_player_map(arguments.player, arguments.referee, locations)
    if arguments.sheet:
        comparison_sheet(arguments.player, arguments.referee, locations, arguments.sheet)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
