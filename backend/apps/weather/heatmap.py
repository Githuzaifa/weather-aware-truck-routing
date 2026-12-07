from datetime import timedelta

from .service import load_forecasts

GRID_STEP = 0.5
HOURS = 48


def corridor_cells(anchors, step=GRID_STEP):
    cells = set()
    for lat, lng in anchors:
        row, col = round(lat / step), round(lng / step)
        for d_row in (-1, 0, 1):
            for d_col in (-1, 0, 1):
                cells.add((row + d_row, col + d_col))
    return [(row * step, col * step) for row, col in sorted(cells)]


def build_heatmap(anchors, base_time, intensity_of):
    cells = corridor_cells(anchors)
    end_time = base_time + timedelta(hours=HOURS)
    book = load_forecasts(cells, base_time.date(), end_time.date(), step=GRID_STEP)

    frames = []
    for hour in range(HOURS + 1):
        when = base_time + timedelta(hours=hour)
        points = []
        for lat, lng in cells:
            intensity = intensity_of(book.sample(lat, lng, when))
            if intensity > 0:
                points.append([round(lat, 3), round(lng, 3), intensity])
        frames.append({'hour': hour, 'points': points})

    return {'start_time': base_time.isoformat().replace('+00:00', 'Z'), 'frames': frames}
