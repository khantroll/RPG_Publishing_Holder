"""Text and graphical spoiler checks for player-facing handout assets."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageChops, ImageStat


def forbidden_terms(text: str, terms) -> list[str]:
    lowered = text.casefold()
    return sorted({term for term in terms if term.casefold() in lowered})


def _ink_fraction(image: Image.Image) -> float:
    gray = image.convert("L")
    pixels = list(gray.get_flattened_data())
    return sum(value < 245 for value in pixels) / max(1, len(pixels))


def suspicious_tiles(player: str | Path, referee: str | Path,
                     tile_size: int = 32, similarity: float = .985,
                     minimum_ink: float = .05) -> list[dict]:
    player_image = Image.open(player).convert("RGB")
    referee_image = Image.open(referee).convert("RGB")
    if player_image.size != referee_image.size:
        player_image = player_image.resize(referee_image.size)
    width, height = referee_image.size
    findings = []
    for top in range(0, height, tile_size):
        for left in range(0, width, tile_size):
            box = (left, top, min(width, left + tile_size), min(height, top + tile_size))
            reference_tile = referee_image.crop(box)
            player_tile = player_image.crop(box)
            if _ink_fraction(reference_tile) < minimum_ink:
                continue
            difference = ImageChops.difference(reference_tile, player_tile)
            mean = max(ImageStat.Stat(difference).mean)
            score = 1 - mean / 255
            if score >= similarity and _ink_fraction(player_tile) >= minimum_ink:
                findings.append({"box": box, "similarity": round(score, 5)})
    return findings


def graphical_spoiler_report(player_images, referee_images, **kwargs) -> dict:
    findings = []
    for player in player_images:
        for referee in referee_images:
            for finding in suspicious_tiles(player, referee, **kwargs):
                findings.append({
                    "player": str(player), "referee": str(referee), **finding,
                })
    return {"passed": not findings, "findings": findings}
