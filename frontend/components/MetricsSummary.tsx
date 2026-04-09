'use client'

import type { Metrics } from '@/types'

interface MetricsSummaryProps {
  metrics?: Metrics
  loading?: boolean
}

export function MetricsSummary({ metrics, loading = false }: MetricsSummaryProps) {
  if (loading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="p-4 bg-slate-800 border border-slate-700 rounded-lg animate-pulse">
            <div className="h-4 bg-slate-700 rounded mb-2 w-24"></div>
            <div className="h-6 bg-slate-700 rounded"></div>
          </div>
        ))}
      </div>
    )
  }

  if (!metrics) {
    return (
      <div className="text-center py-8">
        <p className="text-slate-400">Run a backtest to see metrics</p>
      </div>
    )
  }

  const formatPercent = (v?: number | null) => (v != null ? (v > 0 ? '+' : '') + v.toFixed(2) + '%' : 'N/A')
  const formatNumber = (v?: number | null) => (v != null ? v.toFixed(2) : 'N/A')

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Total Return</div>
        <div
          className={`text-2xl font-bold ${
            metrics.total_return && metrics.total_return > 0 ? 'text-fintech-success' : 'text-fintech-danger'
          }`}
        >
          {formatPercent(metrics.total_return)}
        </div>
      </div>

      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Annualized Return</div>
        <div className="text-2xl font-bold text-fintech-accent">
          {formatPercent(metrics.annualized_return)}
        </div>
      </div>

      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Sharpe Ratio</div>
        <div className="text-2xl font-bold text-fintech-accent">
          {formatNumber(metrics.sharpe_ratio)}
        </div>
      </div>

      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Max Drawdown</div>
        <div
          className={`text-2xl font-bold ${
            metrics.max_drawdown && metrics.max_drawdown < 0 ? 'text-fintech-danger' : 'text-white'
          }`}
        >
          {formatPercent(metrics.max_drawdown)}
        </div>
      </div>

      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Win Rate</div>
        <div className="text-2xl font-bold text-fintech-success">
          {formatPercent(metrics.win_rate)}
        </div>
      </div>

      <div className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
        <div className="text-xs font-semibold text-slate-400 uppercase mb-1">Trades</div>
        <div className="text-2xl font-bold text-white">{metrics.total_trades}</div>
      </div>
    </div>
  )
}
