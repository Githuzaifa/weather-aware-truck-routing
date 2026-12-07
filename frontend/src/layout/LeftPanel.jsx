import TripForm from '../features/trip-form/TripForm'
import RouteList from '../features/routes/RouteList'
import Spinner from '../components/Spinner'
import ErrorMessage from '../components/ErrorMessage'

function LeftPanel({ result, loading, error, selectedRouteId, onSubmit, onSelectRoute }) {
  return (
    <aside className="flex h-[48%] w-full shrink-0 flex-col border-b border-slate-200 bg-slate-50 md:h-full md:w-96 md:border-b-0 md:border-r">
      <header className="border-b border-slate-200 bg-white px-5 py-4">
        <h1 className="text-lg font-semibold text-slate-900">Weather-Aware Routing</h1>
        <p className="text-sm text-slate-500">Find the safest route for your load.</p>
      </header>

      <div className="flex-1 space-y-5 overflow-y-auto p-5">
        <TripForm onSubmit={onSubmit} loading={loading} />

        {loading && <Spinner label="Checking the weather along three routes…" />}
        {error && <ErrorMessage message={error} />}

        {result && !loading && (
          <RouteList
            routes={result.routes}
            recommendedId={result.recommended_route_id}
            selectedId={selectedRouteId}
            onSelect={onSelectRoute}
          />
        )}

        {!result && !loading && !error && (
          <p className="text-center text-sm text-slate-500">
            Enter a trip above and we'll compare three routes against the forecast.
          </p>
        )}
      </div>
    </aside>
  )
}

export default LeftPanel
