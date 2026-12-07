import { useState } from 'react'
import LeftPanel from '../layout/LeftPanel'
import MapView from '../features/map/MapView'
import TimeSlider from '../features/heatmap/TimeSlider'
import useTripAnalysis from '../hooks/useTripAnalysis'
import useHeatmapData from '../hooks/useHeatmapData'

function HomePage() {
  const { result, loading, error, analyze } = useTripAnalysis()
  const { heatmap, loading: heatmapLoading } = useHeatmapData(result?.trip_id)
  const [pickedRouteId, setPickedRouteId] = useState(null)
  const [forecastHour, setForecastHour] = useState(0)
  const [showHeatmap, setShowHeatmap] = useState(true)

  const selectedRouteId = pickedRouteId ?? result?.recommended_route_id ?? null
  const heatmapPoints = showHeatmap ? heatmap?.frames[forecastHour]?.points : null

  let sliderStatus = 'idle'
  if (heatmap) sliderStatus = 'ready'
  else if (result && heatmapLoading) sliderStatus = 'loading'

  function handleSubmit(payload) {
    setPickedRouteId(null)
    setForecastHour(0)
    return analyze(payload)
  }

  return (
    <div className="flex h-dvh flex-col md:flex-row">
      <LeftPanel
        result={result}
        loading={loading}
        error={error}
        selectedRouteId={selectedRouteId}
        onSubmit={handleSubmit}
        onSelectRoute={setPickedRouteId}
      />

      <main className="relative min-h-0 flex-1">
        <MapView
          trip={result}
          selectedRouteId={selectedRouteId}
          onSelectRoute={setPickedRouteId}
          heatmapPoints={heatmapPoints}
        />
        <TimeSlider
          hour={forecastHour}
          onChange={setForecastHour}
          startTime={heatmap?.start_time}
          status={sliderStatus}
          showHeatmap={showHeatmap}
          onToggleHeatmap={setShowHeatmap}
        />
      </main>
    </div>
  )
}

export default HomePage
