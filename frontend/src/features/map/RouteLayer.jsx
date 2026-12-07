import { Polyline } from 'react-leaflet'
import { riskColor } from '../../utils/riskColors'

function RouteLayer({ route, selected, onSelect }) {
  const select = { click: () => onSelect(route.id) }

  return (
    <>
      {selected && (
        <Polyline
          positions={route.geometry}
          interactive={false}
          pathOptions={{ color: '#ffffff', weight: 11, opacity: 0.95, lineCap: 'round' }}
        />
      )}
      {route.segments.map((segment, index) => (
        <Polyline
          key={index}
          positions={segment.path}
          eventHandlers={select}
          pathOptions={{
            color: riskColor(segment.risk),
            weight: selected ? 7 : 4,
            opacity: selected ? 1 : 0.5,
            lineCap: 'round',
            lineJoin: 'round',
          }}
        />
      ))}
    </>
  )
}

export default RouteLayer
