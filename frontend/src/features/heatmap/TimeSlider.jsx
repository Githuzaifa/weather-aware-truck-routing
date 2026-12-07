import { formatDateTime } from '../../utils/formatters'

const TICKS = [0, 12, 24, 36, 48]

function TimeSlider({ hour, onChange, startTime, status, showHeatmap, onToggleHeatmap }) {
  const ready = status === 'ready'
  const when = startTime ? formatDateTime(new Date(startTime).getTime() + hour * 3600000) : ''

  return (
    <div className="absolute bottom-4 left-1/2 z-[1000] w-[calc(100%-2rem)] max-w-xl -translate-x-1/2 rounded-xl bg-white/95 p-3 shadow-lg backdrop-blur">
      <div className="mb-1 flex items-center justify-between gap-3 text-sm">
        <div>
          <span className="font-semibold text-slate-800">Forecast</span>
          {ready && (
            <span className="ml-2 text-slate-500">
              {hour === 0 ? 'Departure' : `Departure +${hour}h`} · {when}
            </span>
          )}
          {status === 'loading' && <span className="ml-2 text-slate-500">Loading forecast…</span>}
          {status === 'unavailable' && <span className="ml-2 text-slate-500">Unavailable, search again in a minute</span>}
          {status === 'idle' && <span className="ml-2 text-slate-500">Search a trip to load it</span>}
        </div>
        <label className="flex cursor-pointer items-center gap-1.5 text-xs text-slate-600">
          <input
            type="checkbox"
            className="accent-blue-600"
            checked={showHeatmap}
            onChange={(e) => onToggleHeatmap(e.target.checked)}
            disabled={!ready}
          />
          Heatmap
        </label>
      </div>

      <input
        type="range"
        min="0"
        max="48"
        step="1"
        value={hour}
        disabled={!ready}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label="Forecast hour"
        className="w-full accent-blue-600 disabled:opacity-40"
      />

      <div className="flex justify-between text-[11px] text-slate-400">
        {TICKS.map((tick) => (
          <span key={tick}>{tick === 0 ? 'Departure' : `+${tick}h`}</span>
        ))}
      </div>
    </div>
  )
}

export default TimeSlider
