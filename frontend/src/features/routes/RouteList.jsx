import RouteCard from './RouteCard'

function RouteList({ routes, recommendedId, selectedId, onSelect }) {
  return (
    <section>
      <h2 className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
        {routes.length} route options
      </h2>
      <ul className="space-y-3">
        {routes.map((route) => (
          <li key={route.id}>
            <RouteCard
              route={route}
              recommended={route.id === recommendedId}
              selected={route.id === selectedId}
              onSelect={onSelect}
            />
          </li>
        ))}
      </ul>
    </section>
  )
}

export default RouteList
