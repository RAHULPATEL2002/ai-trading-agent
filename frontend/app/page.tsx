'use client'

import { useState } from 'react'
import type { Strategy, BacktestResult, Metrics, Trade, Rationale, BacktestRequest } from '@/types'
import { api } from '@/services/api'
import { StrategySelector } from '@/components/StrategySelector'
import { BacktestForm } from '@/components/BacktestForm'
import { MetricsSummary } from '@/components/MetricsSummary'

export default function Dashboard() {
  const [selectedStrategy, setSelectedStrategy] = useState<Strategy | undefined>()
  const [result, setResult] = useState<BacktestResult | null>(null)
  const [metrics, setMetrics] = useState<Metrics | null>(null)
  const [loading, setLoading] = useState(false)

  const handleRunBacktest = async (request: BacktestRequest) => {
    setLoading(true)
    try {
      const backtest = await api.runBacktest(request)
      setResult(backtest)

      // Fetch metrics for the backtest
      const metricsData = await api.getMetrics(backtest.backtest_id)
      setMetrics(metricsData)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-fintech-dark py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-12">
          <h1 className="text-4xl font-bold text-white mb-2">Trading Dashboard</h1>
          <p className="text-slate-400">Backtest strategies with AI agent explanations</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
          <div className="lg:col-span-1">
            <StrategySelector onSelect={setSelectedStrategy} selected={selectedStrategy} />
          </div>

          <div className="lg:col-span-2">
            <BacktestForm
              strategy={selectedStrategy}
              onSubmit={handleRunBacktest}
              isLoading={loading}
            />
          </div>
        </div>

        {result && (
          <div className="space-y-8">
            <div>
              <h2 className="text-2xl font-bold text-white mb-6">Backtest Results</h2>
              <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg mb-6">
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Strategy</p>
                    <p className="text-white font-semibold">{result.strategy_name}</p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Total P&L</p>
                    <p
                      className={`font-semibold ${
                        result.total_pnl >= 0 ? 'text-fintech-success' : 'text-fintech-danger'
                      }`}
                    >
                      ${result.total_pnl.toFixed(2)}
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Return %</p>
                    <p
                      className={`font-semibold ${
                        result.return_pct >= 0 ? 'text-fintech-success' : 'text-fintech-danger'
                      }`}
                    >
                      {result.return_pct.toFixed(2)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-slate-400 text-sm mb-1">Trades</p>
                    <p className="text-white font-semibold">{result.total_trades}</p>
                  </div>
                </div>
              </div>
            </div>

            <div>
              <h2 className="text-2xl font-bold text-white mb-6">Performance Metrics</h2>
              <MetricsSummary metrics={metrics} loading={loading} />
            </div>

            <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg">
              <p className="text-slate-400">
                View detailed performance, trades, and agent rationales on the other pages.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
