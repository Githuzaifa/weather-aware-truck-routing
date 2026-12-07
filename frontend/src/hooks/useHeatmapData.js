import { useEffect, useState } from 'react'
import { fetchHeatmap } from '../api/tripsApi'

function useHeatmapData(tripId) {
  const [loaded, setLoaded] = useState({ tripId: null, data: null })

  useEffect(() => {
    if (!tripId) return
    let cancelled = false
    fetchHeatmap(tripId)
      .then((data) => {
        if (!cancelled) setLoaded({ tripId, data })
      })
      .catch(() => {
        if (!cancelled) setLoaded({ tripId, data: null })
      })
    return () => {
      cancelled = true
    }
  }, [tripId])

  const ready = loaded.tripId === tripId
  return {
    heatmap: ready ? loaded.data : null,
    loading: Boolean(tripId) && !ready,
  }
}

export default useHeatmapData
