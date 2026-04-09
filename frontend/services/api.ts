import type {
  Strategy,
  BacktestRequest,
  BacktestResult,
  Metrics,
  Trade,
  Rationale,
} from '@/types'

const rawBase = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const API_BASE = rawBase.replace(/\/$/, '') + (rawBase.endsWith('/api/v1') ? '' : '/api/v1')

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const error = await response.text()
    throw new Error(error || `HTTP ${response.status}`)
  }
  return (await response.json()) as T
}

export const api = {
  // Strategy endpoints
  async getStrategies(): Promise<Strategy[]> {
    const response = await fetch(`${API_BASE}/backtest/strategies`)
    return handleResponse<Strategy[]>(response)
  },

  // Backtest endpoints
  async runBacktest(request: BacktestRequest): Promise<BacktestResult> {
    const normalize = (d: string | Date): string => {
      if (!d) return ''
      if (typeof d === 'string') {
        // If date is YYYY-MM-DD, append time
        if (/^\d{4}-\d{2}-\d{2}$/.test(d)) return `${d}T00:00:00`
        // If already ISO-like, return as-is
        return d
      }
      // Date instance -> YYYY-MM-DDT00:00:00
      const yyyy = d.getFullYear()
      const mm = String(d.getMonth() + 1).padStart(2, '0')
      const dd = String(d.getDate()).padStart(2, '0')
      return `${yyyy}-${mm}-${dd}T00:00:00`
    }

    const payload: Omit<BacktestRequest, 'start_date' | 'end_date'> & {
      start_date: string
      end_date: string
    } = {
      strategy_name: request.strategy_name,
      symbol: request.symbol,
      timeframe: request.timeframe,
      starting_capital: request.starting_capital,
      start_date: normalize(request.start_date as string | Date),
      end_date: normalize(request.end_date as string | Date),
    }

    const response = await fetch(`${API_BASE}/backtest/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    return handleResponse<BacktestResult>(response)
  },

  async getMetrics(backtestId: string): Promise<Metrics> {
    const response = await fetch(`${API_BASE}/backtest/${backtestId}/metrics`)
    return handleResponse<Metrics>(response)
  },

  async getTrades(backtestId: string): Promise<Trade[]> {
    const response = await fetch(`${API_BASE}/backtest/${backtestId}/trades`)
    return handleResponse<Trade[]>(response)
  },

  async getRationales(backtestId: string): Promise<Rationale[]> {
    const response = await fetch(`${API_BASE}/backtest/${backtestId}/rationales`)
    return handleResponse<Rationale[]>(response)
  },
}
