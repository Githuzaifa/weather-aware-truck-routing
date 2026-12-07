import { RISK_ORDER, riskColor, riskLabel } from '../../utils/riskColors'
import { formatMiles } from '../../utils/formatters'

function RiskBar({ miles }) {
  const total = RISK_ORDER.reduce((sum, level) => sum + (miles[level] ?? 0), 0) || 1
  const present = RISK_ORDER.filter((level) => miles[level] > 0)

  return (
    <div className="mt-3">
      <div className="flex h-2 overflow-hidden rounded-full bg-slate-100">
        {present.map((level) => (
          <div
            key={level}
            title={`${riskLabel(level)}: ${formatMiles(miles[level])}`}
            style={{ width: `${(miles[level] / total) * 100}%`, backgroundColor: riskColor(level) }}
          />
        ))}
      </div>
      <ul className="mt-2 flex flex-wrap gap-x-3 gap-y-1 text-xs text-slate-600">
        {present.map((level) => (
          <li key={level} className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full" style={{ backgroundColor: riskColor(level) }} />
            {riskLabel(level)} {formatMiles(miles[level])}
          </li>
        ))}
      </ul>
    </div>
  )
}

export default RiskBar
