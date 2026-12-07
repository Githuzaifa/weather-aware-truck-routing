import { CircleMarker, Tooltip } from 'react-leaflet'

function EndpointMarker({ place, kind }) {
  return (
    <CircleMarker
      center={[place.lat, place.lng]}
      radius={9}
      pathOptions={{
        color: '#ffffff',
        weight: 3,
        fillColor: kind === 'origin' ? '#0f172a' : '#2563eb',
        fillOpacity: 1,
      }}
    >
      <Tooltip direction="top" offset={[0, -8]} permanent>
        {place.label}
      </Tooltip>
    </CircleMarker>
  )
}

export default EndpointMarker
