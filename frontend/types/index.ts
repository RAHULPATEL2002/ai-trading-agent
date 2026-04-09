export interface Strategy {
  name: string
  type: string
  description: string
}

export interface BacktestRequest {
  strategy_name: string
  symbol: string
  timeframe: string
  start_date: string | Date
  end_date: string | Date
  starting_capital: number
}

export interface BacktestResult {
  backtest_id: string
  strategy_name: string
  start_date: string
  end_date: string
  starting_capital: number
  ending_equity: number
  total_pnl: number
  return_pct: number
  total_trades: number
  timestamp: string
}

export interface Metrics {
  total_return?: number
  annualized_return?: number
  sharpe_ratio?: number
  max_drawdown?: number
  win_rate?: number
  total_trades: number
  ending_equity: number
}

export interface Trade {
  id: string
  symbol: string
  side: string
  quantity: number
  price: number
  executed_at: string
}

export interface Rationale {
  timestamp: string
  symbol: string
  action: string
  confidence: number
  reasoning?: string
}
