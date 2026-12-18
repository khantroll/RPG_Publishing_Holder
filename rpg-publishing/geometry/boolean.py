"""Optional exact polygon operations.

Shapely is deliberately optional: the canonical JSON and SVG mask renderer do
not require it. Consumers that need exact area/union measurements can install
Shapely and call ``union_regions``; without it they should use the renderer's
deterministic union mask and must not claim exact CAD/navigation semantics.
"""
try:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
except ImportError:  # pragma: no cover - environment-dependent
    Polygon = None
    unary_union = None


def available():
    return unary_union is not None


def union_regions(map_data):
    """Return an exact Shapely union, or raise a clear optional-dependency error."""
    if not available():
        raise RuntimeError('Exact polygon union requires optional Shapely; SVG mask union remains available')
    geometries = []
    for region in map_data['regions']:
        if region['kind'] != 'polygon':
            raise ValueError('Exact union currently supports polygon regions only')
        holes = region.get('holes', [])
        geometries.append(Polygon(region['points'], holes))
    return unary_union(geometries)
