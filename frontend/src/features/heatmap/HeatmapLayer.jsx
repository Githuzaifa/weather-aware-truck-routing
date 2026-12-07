import { useEffect, useRef } from 'react'
import { useMap } from 'react-leaflet'
import { HeatLayer } from 'leaflet.heat'
import { HEAT_GRADIENT } from '../../utils/riskColors'

function HeatmapLayer({ points }) {
  const map = useMap()
  const layerRef = useRef(null)

  useEffect(() => {
    const layer = new HeatLayer([], {
      radius: 34,
      blur: 26,
      maxZoom: 9,
      max: 1,
      minOpacity: 0.3,
      gradient: HEAT_GRADIENT,
    })
    layer.addTo(map)
    layerRef.current = layer
    return () => {
      map.removeLayer(layer)
      layerRef.current = null
    }
  }, [map])

  useEffect(() => {
    layerRef.current?.setLatLngs(points)
  }, [points])

  return null
}

export default HeatmapLayer
