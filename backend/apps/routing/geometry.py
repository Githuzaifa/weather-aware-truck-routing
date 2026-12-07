import math
from bisect import bisect_right

EARTH_RADIUS_MILES = 3958.8
SPUR_CELL_DEGREES = 0.002
MIN_SPUR_MILES = 1.0


def haversine_miles(a, b):
    lat1, lng1 = map(math.radians, a)
    lat2, lng2 = map(math.radians, b)
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * math.asin(math.sqrt(h))


def cumulative_miles(points, total_miles):
    cumulative = [0.0]
    for previous, current in zip(points, points[1:]):
        cumulative.append(cumulative[-1] + haversine_miles(previous, current))
    measured = cumulative[-1]
    if measured == 0:
        return cumulative
    scale = total_miles / measured
    return [value * scale for value in cumulative]


def point_at_mile(points, cumulative, mile):
    mile = min(max(mile, 0.0), cumulative[-1])
    index = min(bisect_right(cumulative, mile) - 1, len(points) - 2)
    span = cumulative[index + 1] - cumulative[index]
    share = 0.0 if span == 0 else (mile - cumulative[index]) / span
    lat = points[index][0] + (points[index + 1][0] - points[index][0]) * share
    lng = points[index][1] + (points[index + 1][1] - points[index][1]) * share
    return (lat, lng)


def slice_between(points, cumulative, start_mile, end_mile):
    first = bisect_right(cumulative, start_mile)
    last = bisect_right(cumulative, end_mile)
    path = [point_at_mile(points, cumulative, start_mile)]
    path.extend(points[first:last])
    path.append(point_at_mile(points, cumulative, end_mile))
    return [point for i, point in enumerate(path) if i == 0 or point != path[i - 1]]


def _offset(point, start, end):
    px, py = point[1], point[0]
    ax, ay = start[1], start[0]
    dx, dy = end[1] - ax, end[0] - ay
    length = dx * dx + dy * dy
    if length == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def simplify(points, tolerance=0.001):
    if len(points) < 3:
        return list(points)
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        low, high = stack.pop()
        farthest, farthest_gap = None, tolerance
        for i in range(low + 1, high):
            gap = _offset(points[i], points[low], points[high])
            if gap > farthest_gap:
                farthest, farthest_gap = i, gap
        if farthest is not None:
            keep[farthest] = True
            stack.append((low, farthest))
            stack.append((farthest, high))
    return [point for point, kept in zip(points, keep) if kept]


def path_miles(points):
    return sum(haversine_miles(previous, current) for previous, current in zip(points, points[1:]))


def remove_spurs(points):
    kept, travelled, keys = [], [], []
    cells = {}
    for point in points:
        row, col = round(point[0] / SPUR_CELL_DEGREES), round(point[1] / SPUR_CELL_DEGREES)
        total = travelled[-1] + haversine_miles(kept[-1], point) if kept else 0.0
        revisited = [
            index
            for d_row in (-1, 0, 1)
            for d_col in (-1, 0, 1)
            for index in cells.get((row + d_row, col + d_col), [])
            if total - travelled[index] > MIN_SPUR_MILES
        ]
        if revisited:
            back_to = min(revisited)
            while len(kept) > back_to + 1:
                cells[keys.pop()].pop()
                kept.pop()
                travelled.pop()
            if point == kept[-1]:
                continue
            total = travelled[-1] + haversine_miles(kept[-1], point)
        cells.setdefault((row, col), []).append(len(kept))
        keys.append((row, col))
        kept.append(point)
        travelled.append(total)
    return kept
