"""Optional exact polygon operations.

Shapely is deliberately optional: the canonical JSON and SVG mask renderer do
not require it. Consumers that need exact area/union measurements can install
Shapely and call ``union_regions``; without it they should use the renderer's
deterministic union mask and must not claim exact CAD/navigation semantics.
"""
try:
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
except ImportError:  # pragma: no cover - environment-dependent
    Point = Polygon = None
    unary_union = None


def available():
    return unary_union is not None


def union_regions(map_data):
    """Return an exact Shapely union, or raise a clear optional-dependency error."""
    if not available():
        raise RuntimeError('Exact polygon union requires optional Shapely; SVG mask union remains available')
    geometries = []
    for region in map_data['regions']:
        if region['kind'] == 'polygon':
            geometries.append(Polygon(region['points'], region.get('holes', [])))
        elif region['kind'] == 'circle':
            geometries.append(Point(region['center']).buffer(region['radius'], quad_segs=32))
        else:
            raise ValueError('Unsupported region kind')
    result = unary_union(geometries)
    if not result.is_valid:
        raise ValueError('Invalid polygon union')
    return result
