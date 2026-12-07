export const RISK_ORDER = ['low', 'moderate', 'high', 'severe', 'no_travel']

export const RISK_STYLES = {
  low: { label: 'Low', color: '#22c55e' },
  moderate: { label: 'Moderate', color: '#eab308' },
  high: { label: 'High', color: '#f97316' },
  severe: { label: 'Severe', color: '#dc2626' },
  no_travel: { label: 'No travel', color: '#6b21a8' },
}

const HEAT_LEVELS = { 0.4: 'moderate', 0.6: 'high', 0.8: 'severe', 1: 'no_travel' }

export function riskColor(level) {
  return RISK_STYLES[level]?.color ?? '#94a3b8'
}

export function riskLabel(level) {
  return RISK_STYLES[level]?.label ?? 'Unknown'
}

export function heatColor(intensity) {
  return riskColor(HEAT_LEVELS[intensity])
}
