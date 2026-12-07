import { useEffect } from 'react'
import { useMap } from 'react-leaflet'

function FitBounds({ routes }) {
  const map = useMap()

  useEffect(() => {
    if (!routes.length) return
    map.fitBounds(
      routes.flatMap((route) => route.geometry),
      { paddingTopLeft: [40, 40], paddingBottomRight: [40, 130] },
    )
  }, [routes, map])

  return null
}

export default FitBounds
