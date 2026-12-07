import { MapContainer, Pane, TileLayer } from 'react-leaflet'
import FitBounds from './FitBounds'
import RouteLayer from './RouteLayer'
import CheckpointMarker from './CheckpointMarker'
import EndpointMarker from './EndpointMarker'
import Legend from './Legend'
import HeatmapLayer from '../heatmap/HeatmapLayer'

const US_CENTER = [39.5, -98.35]

function MapView({ trip, selectedRouteId, onSelectRoute, heatmapPoints, heatmapCellDegrees }) {
  const routes = trip?.routes ?? []
  const selected = routes.find((route) => route.id === selectedRouteId)
  const others = routes.filter((route) => route.id !== selectedRouteId)

  return (
    <div className="absolute inset-0">
      <MapContainer center={US_CENTER} zoom={4} className="h-full w-full">
        <TileLayer
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          attribution="&copy; OpenStreetMap contributors"
        />

        <FitBounds routes={routes} />
        {heatmapPoints && <HeatmapLayer points={heatmapPoints} cellDegrees={heatmapCellDegrees} />}

        <Pane name="routes" style={{ zIndex: 450 }}>
          {others.map((route) => (
            <RouteLayer key={route.id} route={route} selected={false} onSelect={onSelectRoute} />
          ))}
          {selected && <RouteLayer route={selected} selected onSelect={onSelectRoute} />}
          {selected?.checkpoints.map((checkpoint) => (
            <CheckpointMarker key={checkpoint.mile} checkpoint={checkpoint} />
          ))}
          {trip && <EndpointMarker place={trip.origin} kind="origin" />}
          {trip && <EndpointMarker place={trip.destination} kind="destination" />}
        </Pane>
      </MapContainer>

      <Legend />
    </div>
  )
}

export default MapView
