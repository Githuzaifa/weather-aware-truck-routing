import { useMemo } from 'react'
import { ImageOverlay } from 'react-leaflet'
import { renderHeatImage } from './renderHeatImage'

function HeatmapLayer({ points, cellDegrees }) {
  const image = useMemo(() => renderHeatImage(points, cellDegrees), [points, cellDegrees])

  if (!image) return null

  return <ImageOverlay url={image.url} bounds={image.bounds} opacity={0.6} />
}

export default HeatmapLayer
