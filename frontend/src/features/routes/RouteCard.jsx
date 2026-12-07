import RecommendationBadge from './RecommendationBadge'
import RiskBar from './RiskBar'
import { formatDateTime, formatDuration, formatMiles } from '../../utils/formatters'

function RouteCard({ route, recommended, selected, onSelect }) {
  const { summary } = route
  const blocked = summary.miles.no_travel > 0

  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={() => onSelect(route.id)}
      className={`w-full rounded-xl border bg-white p-4 text-left shadow-sm transition hover:shadow-md ${
        selected ? 'border-blue-500 ring-2 ring-blue-200' : 'border-slate-200'
      }`}
    >
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-semibold text-slate-900">{route.name}</h3>
        {recommended && <RecommendationBadge />}
      </div>

      <p className="mt-1 text-sm text-slate-700">
        {formatMiles(route.distance_miles)} · {formatDuration(route.duration_minutes)}
      </p>
      <p className="text-xs text-slate-500">Arrives {formatDateTime(route.arrival)}</p>

      <RiskBar miles={summary.miles} />

      <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
        <span>Average risk {summary.average_risk.toFixed(1)} / 4</span>
        {blocked && <span className="font-medium text-purple-700">No-travel conditions</span>}
      </div>
    </button>
  )
}

export default RouteCard
