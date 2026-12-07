import { heatColor } from '../../utils/riskColors'

const CELL_PIXELS = 12

const mercator = (lat) => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360))

export function renderHeatImage(points, cellDegrees) {
  if (!points.length) return null

  const lats = points.map((point) => point[0])
  const lngs = points.map((point) => point[1])
  const south = Math.min(...lats) - cellDegrees
  const north = Math.max(...lats) + cellDegrees
  const west = Math.min(...lngs) - cellDegrees
  const east = Math.max(...lngs) + cellDegrees
  const top = mercator(north)
  const bottom = mercator(south)

  const canvas = document.createElement('canvas')
  canvas.width = Math.ceil(((east - west) / cellDegrees) * CELL_PIXELS)
  canvas.height = Math.ceil((canvas.width * (top - bottom)) / (((east - west) * Math.PI) / 180))
  const context = canvas.getContext('2d')

  const worstLast = [...points].sort((a, b) => a[2] - b[2])
  for (const [lat, lng, intensity] of worstLast) {
    const x = ((lng - west) / (east - west)) * canvas.width
    const y = ((top - mercator(lat)) / (top - bottom)) * canvas.height
    const radius = CELL_PIXELS
    const color = heatColor(intensity)
    const glow = context.createRadialGradient(x, y, 0, x, y, radius)
    glow.addColorStop(0, color)
    glow.addColorStop(0.5, color)
    glow.addColorStop(1, `${color}00`)
    context.fillStyle = glow
    context.fillRect(x - radius, y - radius, radius * 2, radius * 2)
  }

  return {
    url: canvas.toDataURL(),
    bounds: [
      [south, west],
      [north, east],
    ],
  }
}
