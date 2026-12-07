import { useState } from 'react'
import { toLocalInputValue } from '../../utils/formatters'

const SPACING_OPTIONS = [10, 25, 50]

const inputClass =
  'w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200'

function Field({ label, htmlFor, hint, children }) {
  return (
    <div>
      <label htmlFor={htmlFor} className="mb-1 block text-sm font-medium text-slate-700">
        {label}
      </label>
      {children}
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  )
}

function TripForm({ onSubmit, loading }) {
  const [origin, setOrigin] = useState('')
  const [destination, setDestination] = useState('')
  const [departure, setDeparture] = useState(() =>
    toLocalInputValue(new Date(Date.now() + 60 * 60 * 1000)),
  )
  const [weight, setWeight] = useState('40000')
  const [spacing, setSpacing] = useState(25)
  const [formError, setFormError] = useState('')

  function handleSubmit(event) {
    event.preventDefault()
    if (origin.trim().toLowerCase() === destination.trim().toLowerCase()) {
      setFormError('Origin and destination need to be different places.')
      return
    }
    setFormError('')
    onSubmit({
      origin: origin.trim(),
      destination: destination.trim(),
      departure: new Date(departure).toISOString(),
      weight_lbs: Number(weight),
      spacing_miles: spacing,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <Field label="Origin" htmlFor="origin">
        <input
          id="origin"
          className={inputClass}
          value={origin}
          onChange={(e) => setOrigin(e.target.value)}
          placeholder="e.g. Dallas, TX"
          required
        />
      </Field>

      <Field label="Destination" htmlFor="destination">
        <input
          id="destination"
          className={inputClass}
          value={destination}
          onChange={(e) => setDestination(e.target.value)}
          placeholder="e.g. Atlanta, GA"
          required
        />
      </Field>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 md:grid-cols-1 xl:grid-cols-2">
        <Field label="Departure" htmlFor="departure">
          <input
            id="departure"
            type="datetime-local"
            className={inputClass}
            value={departure}
            onChange={(e) => setDeparture(e.target.value)}
            required
          />
        </Field>

        <Field label="Load weight (lb)" htmlFor="weight">
          <input
            id="weight"
            type="number"
            min="1"
            max="150000"
            step="1"
            className={inputClass}
            value={weight}
            onChange={(e) => setWeight(e.target.value)}
            required
          />
        </Field>
      </div>
      <p className="-mt-2 text-xs text-slate-500">
        Heavier loads face stricter wind limits, so weight changes the risk.
      </p>

      <div>
        <span className="mb-1 block text-sm font-medium text-slate-700">Check weather every</span>
        <div className="grid grid-cols-3 gap-2">
          {SPACING_OPTIONS.map((miles) => (
            <button
              key={miles}
              type="button"
              aria-pressed={spacing === miles}
              onClick={() => setSpacing(miles)}
              className={`rounded-lg border px-3 py-2 text-sm transition ${
                spacing === miles
                  ? 'border-blue-600 bg-blue-600 text-white'
                  : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-50'
              }`}
            >
              {miles} mi
            </button>
          ))}
        </div>
      </div>

      {formError && <p className="text-sm text-red-600">{formError}</p>}

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-blue-300"
      >
        {loading ? 'Finding routes…' : 'Find safest route'}
      </button>
    </form>
  )
}

export default TripForm
