const API_URL = import.meta.env.VITE_API_URL

async function request(path, options) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${response.status})`)
  }
  return response.json()
}

export async function analyzeTrip(payload) {

  return request('/api/trips/analyze/', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export async function fetchHeatmap(tripId) {

  return request(`/api/trips/${tripId}/heatmap/`)
}
