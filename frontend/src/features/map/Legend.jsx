import { RISK_ORDER, riskColor, riskLabel } from '../../utils/riskColors'

function Legend() {
  return (
    <div className="absolute right-3 top-3 z-[1000] hidden rounded-xl bg-white/95 p-3 text-xs shadow-lg sm:block">
      <p className="mb-2 font-semibold text-slate-700">Weather risk</p>
      <ul className="space-y-1.5">
        {RISK_ORDER.map((level) => (
          <li key={level} className="flex items-center gap-2 text-slate-600">
            <span className="h-1.5 w-5 rounded-full" style={{ backgroundColor: riskColor(level) }} />
            {riskLabel(level)}
          </li>
        ))}
      </ul>
    </div>
  )
}

export default Legend
