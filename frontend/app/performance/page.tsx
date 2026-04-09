'use client'

import { useSearchParams } from 'next/navigation'

export default function Performance() {
  const searchParams = useSearchParams()
  const backtestId = searchParams.get('backtest_id')

  return (
    <div className="min-h-screen bg-fintech-dark py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h1 className="text-4xl font-bold text-white mb-2">Performance Analysis</h1>
        <p className="text-slate-400 mb-8">Detailed metrics and equity curve analysis</p>

        {!backtestId ? (
          <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg text-center">
            <p className="text-slate-400 mb-4">Run a backtest from the Dashboard to view performance metrics.</p>
            <a
              href="/"
              className="inline-block px-4 py-2 bg-fintech-accent hover:bg-blue-600 text-white rounded transition"
            >
              Go to Dashboard
            </a>
          </div>
        ) : (
          <div className="space-y-8">
            <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg">
              <h2 className="text-xl font-semibold text-white mb-4">Equity Curve</h2>
              <div className="h-64 flex items-center justify-center bg-slate-900 rounded border border-slate-700">
                <p className="text-slate-400">Chart visualization coming soon</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg">
                <h3 className="text-lg font-semibold text-white mb-4">Risk Metrics</h3>
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Max Drawdown</span>
                    <span className="text-fintech-danger">-15.2%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Sharpe Ratio</span>
                    <span className="text-white font-semibold">1.45</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Volatility</span>
                    <span className="text-white font-semibold">12.3%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Sortino Ratio</span>
                    <span className="text-white font-semibold">1.89</span>
                  </div>
                </div>
              </div>

              <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg">
                <h3 className="text-lg font-semibold text-white mb-4">Return Metrics</h3>
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between">
                    <span className="text-slate-400">Total Return</span>
                    <span className="text-fintech-success">+24.5%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Annualized Return</span>
                    <span className="text-white font-semibold">28.3%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Monthly Avg</span>
                    <span className="text-white font-semibold">2.1%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">Best Month</span>
                    <span className="text-fintech-success">+8.2%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
