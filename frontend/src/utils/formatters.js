export function formatMiles(miles) {
  return `${Math.round(miles).toLocaleString()} mi`
}

export function formatDuration(totalMinutes) {
  const rounded = Math.round(totalMinutes)
  const hours = Math.floor(rounded / 60)
  const minutes = rounded % 60
  return hours ? `${hours}h ${minutes}m` : `${minutes}m`
}

export function formatDateTime(value) {
  return new Date(value).toLocaleString([], {
    weekday: 'short',
    hour: 'numeric',
    minute: '2-digit',
  })
}

export function toLocalInputValue(date) {
  const offsetMs = date.getTimezoneOffset() * 60000
  return new Date(date.getTime() - offsetMs).toISOString().slice(0, 16)
}
