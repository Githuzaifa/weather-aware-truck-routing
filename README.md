# Weather-Aware Truck Routing

A React + Django app that helps a truck driver choose the safest route, based on the weather they will meet along the way, the weight of the load and the travel time.

- **Live app:** _add Vercel URL_
- **API:** _add Render URL_
- **Walkthrough:** _add Loom URL_

The API is hosted on a free tier that sleeps when idle, so the first search can take about a minute.

## What it does

The driver enters an origin, destination, departure date and time, load weight and a checkpoint spacing (10, 25 or 50 miles). The app then:

1. Builds up to three route options.
2. Places checkpoints along each route and estimates when the truck reaches each one.
3. Looks up the forecast for each checkpoint at that estimated arrival time.
4. Rates every checkpoint using the risk table and load rules.
5. Ranks the routes and marks the recommended one.
6. Draws the routes, colored by risk, with clickable checkpoints and route summaries.
7. Shows a weather heatmap around the routes with a 0–48 hour forecast slider.

## Tech stack

| Part | Tools |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Leaflet, react-leaflet, leaflet.heat |
| Backend | Django, Django REST Framework, django-cors-headers |
| Data | OSRM (routing), Nominatim (geocoding), Open-Meteo (weather), OpenStreetMap (map tiles) |

None of these services needs an API key. There is no database.

## Running locally

You need Python 3.12 or newer and Node 22.12 or newer.

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env
python manage.py runserver
```

On Ubuntu you may first need `sudo apt install python3-venv`. The API runs at `http://localhost:8000`.

### Frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

The app runs at `http://localhost:5173`.

### Tests

```bash
cd backend
source venv/bin/activate
python manage.py test apps
```

The tests cover the risk thresholds and load rules, geometry, checkpoint sampling, route alternatives, ranking and API validation. They do not call any external service.

## Project structure

```
backend/
  config/            settings and root URLs
  apps/
    trips/           API views, validation and the services that run a search
    routing/         geocoding, route provider, alternative routes, geometry
    checkpoints/     checkpoint positions and arrival times
    weather/         forecast provider, caching, heatmap grid
    risk/            thresholds, classifier, load rules
    recommendation/  route scoring and ranking
frontend/src/
  api/               calls to the backend
  hooks/             request and loading state
  pages/             the single page, which owns the shared state
  layout/            left panel
  features/          trip form, route cards, map, heatmap
  components/        spinner and error message
  utils/             formatting and risk colors
```

The domain logic (risk, ranking, geometry, sampling) is plain Python, separate from the HTTP layer. Routing and weather sit behind small provider classes so a service can be replaced without touching the rest.

## How a search works

```
form -> POST /api/trips/analyze/
  geocode origin and destination
  fetch routes
  sample checkpoints and arrival times
  fetch forecasts
  classify risk
  score and rank
<- routes, checkpoints, summaries, recommendation, trip_id

then -> GET /api/trips/<trip_id>/heatmap/
<- 49 hourly frames of [lat, lng, intensity]
```

The heatmap loads once per search. Moving the slider only switches frames in the browser, so it makes no further requests.

## API

### `POST /api/trips/analyze/`

```json
{
  "origin": "Dallas, TX",
  "destination": "Atlanta, GA",
  "departure": "2026-12-08T14:00:00Z",
  "weight_lbs": 40000,
  "spacing_miles": 25
}
```

Validation: departure can be up to 14 days ahead (and no more than 2 hours in the past), weight is 1 to 150,000 lb, and spacing is 10, 25 or 50.

The response holds `trip_id`, `origin`, `destination`, `recommended_route_id` and `routes`, ordered best first. Each route has its distance, duration, arrival time, geometry, colored segments, checkpoints and a risk summary.

Errors come back as `{"detail": "..."}`.

### `GET /api/trips/<trip_id>/heatmap/`

Returns `start_time` and `frames`. A trip is kept for 30 minutes.

## Risk rules

| Condition | Low | Moderate | High | Severe | No Travel |
|---|---|---|---|---|---|
| Wind (mph) | under 25 | 25 to under 35 | 35 to under 45 | 45 to under 55 | 55 and above |
| Rain (in/hr) | under 0.10 | 0.10 to under 0.25 | 0.25 to under 0.50 | 0.50 to 1.00 | over 1.00 |
| Snow (in/hr) | under 0.5 | 0.5 to under 1.0 | 1.0 to under 2.0 | 2.0 to 3.0 | over 3.0 |

Each condition is rated on its own and the worst one wins. Load rules can then raise the level, never lower it:

- Wind of 55 mph or more: No Travel for any load.
- Wind 45 to under 55 mph with a load over 30,000 lb: No Travel.
- Wind 35 to under 45 mph with a load over 40,000 lb: Severe.

## Route recommendation

Routes are compared in this order, and each criterion only matters if the ones above it are tied:

1. Fewest Severe miles
2. Fewest High miles
3. Lowest average risk (weighted by distance, 0 = Low to 4 = No Travel)
4. Shortest travel time

## Assumptions

- **Boundary values:** where the table's ranges touch (for example 0.25 in/hr), the value takes the higher level.
- **No Travel in ranking:** No Travel miles are counted together with Severe miles.
- **Stretches:** the risk at a checkpoint applies to the road up to the next checkpoint.
- **Arrival times:** the route's driving time is spread evenly over its distance.
- **Wind:** sustained wind at 10 m, not gusts.
- **Rain and snow:** rain includes showers; snow is snowfall depth in inches per hour.
- **Forecast hour:** the hour nearest to the arrival time is used.
- **Three routes:** OSRM often returns only one or two. The app then requests detours through points to either side, and discards near-duplicates and routes more than 60% longer than the first.
- **Heatmap:** built on a grid of roughly 30 miles around the routes. Intensity is the risk level for the entered load. Slider hour 0 is the current hour, not the departure time.

## Deployment

**Backend (Render)**, with root directory `backend`:

- Build: `pip install -r requirements.txt`
- Start: `gunicorn config.wsgi --workers 1 --timeout 120`
- Environment: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`

**Frontend (Vercel)**, with root directory `frontend`:

- Environment: `VITE_API_URL` set to the backend URL
