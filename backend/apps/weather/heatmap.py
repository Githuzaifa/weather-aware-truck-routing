from datetime import datetime, timedelta, timezone

from .service import load_forecasts

GRID_STEP = 0.5
HOURS = 48
MAX_CELLS = 180
FORECAST_DAYS = 16


def corridor_cells(anchors, step=GRID_STEP):
    cells = set()
    for lat, lng in anchors:
        row, col = round(lat / step), round(lng / step)
        for d_row in (-1, 0, 1):
            for d_col in (-1, 0, 1):
                cells.add((row + d_row, col + d_col))
    return [(row * step, col * step) for row, col in sorted(cells)]


def fit_corridor(anchors):
    step = GRID_STEP
    cells = corridor_cells(anchors, step)
    while len(cells) > MAX_CELLS:
        step = round(step * 1.25, 3)
        cells = corridor_cells(anchors, step)
    return cells, step


def build_heatmap(anchors, base_time, intensity_of):
    cells, step = fit_corridor(anchors)
    end_time = base_time + timedelta(hours=HOURS)
    last_date = datetime.now(timezone.utc).date() + timedelta(days=FORECAST_DAYS - 1)
    book = load_forecasts(cells, base_time.date(), min(end_time.date(), last_date), step=step)

    frames = []
    for hour in range(HOURS + 1):
        when = base_time + timedelta(hours=hour)
        points = []
        for lat, lng in cells:
            intensity = intensity_of(book.sample(lat, lng, when))
            if intensity > 0:
                points.append([round(lat, 3), round(lng, 3), intensity])
        frames.append({'hour': hour, 'points': points})

    return {
        'start_time': base_time.isoformat().replace('+00:00', 'Z'),
        'cell_degrees': step,
        'frames': frames,
    }
