import { useCallback, useState } from 'react'
import { analyzeTrip } from '../api/tripsApi'

function useTripAnalysis() {
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const analyze = useCallback(async (payload) => {
    setLoading(true)
    setError('')
    try {
      setResult(await analyzeTrip(payload))
    } catch (err) {
      setResult(null)
      setError(err.message || 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }, [])

  return { result, loading, error, analyze }
}

export default useTripAnalysis
