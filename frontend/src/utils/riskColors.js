export const RISK_ORDER = ['low', 'moderate', 'high', 'severe', 'no_travel']

export const RISK_STYLES = {
  low: { label: 'Low', color: '#22c55e' },
  moderate: { label: 'Moderate', color: '#eab308' },
  high: { label: 'High', color: '#f97316' },
  severe: { label: 'Severe', color: '#dc2626' },
  no_travel: { label: 'No travel', color: '#6b21a8' },
}

export const HEAT_GRADIENT = {
  0.15: '#22c55e',
  0.4: '#eab308',
  0.6: '#f97316',
  0.8: '#dc2626',
  1: '#6b21a8',
}

export function riskColor(level) {
  return RISK_STYLES[level]?.color ?? '#94a3b8'
}

export function riskLabel(level) {
  return RISK_STYLES[level]?.label ?? 'Unknown'
}
