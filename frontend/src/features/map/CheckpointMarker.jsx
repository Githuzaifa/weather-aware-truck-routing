import { CircleMarker, Popup } from 'react-leaflet'
import { riskColor, riskLabel } from '../../utils/riskColors'
import { formatDateTime } from '../../utils/formatters'

function CheckpointMarker({ checkpoint }) {
  const { mile, lat, lng, eta, wind_mph, rain_in_hr, snow_in_hr, risk } = checkpoint

  return (
    <CircleMarker
      center={[lat, lng]}
      radius={6}
      pathOptions={{ color: '#ffffff', weight: 2, fillColor: riskColor(risk), fillOpacity: 1 }}
    >
      <Popup>
        <div className="min-w-40 text-sm text-slate-700">
          <p className="font-semibold text-slate-900">Mile {Math.round(mile)}</p>
          <p className="text-xs text-slate-500">{formatDateTime(eta)}</p>
          <span
            className="mt-2 inline-block rounded-full px-2 py-0.5 text-xs font-semibold text-white"
            style={{ backgroundColor: riskColor(risk) }}
          >
            {riskLabel(risk)}
          </span>
          <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-xs">
            <dt className="text-slate-500">Wind</dt>
            <dd>{wind_mph} mph</dd>
            <dt className="text-slate-500">Rain</dt>
            <dd>{rain_in_hr} in/hr</dd>
            <dt className="text-slate-500">Snow</dt>
            <dd>{snow_in_hr} in/hr</dd>
          </dl>
        </div>
      </Popup>
    </CircleMarker>
  )
}

export default CheckpointMarker
