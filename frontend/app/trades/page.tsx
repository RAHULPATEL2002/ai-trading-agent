'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import type { Trade } from '@/types'
import { api } from '@/services/api'
import { TradesTable } from '@/components/TradesTable'

export default function Trades() {
  const searchParams = useSearchParams()
  const backtestId = searchParams.get('backtest_id')
  const [trades, setTrades] = useState<Trade[] | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (backtestId) {
      setLoading(true)
      api
        .getTrades(backtestId)
        .then(setTrades)
        .finally(() => setLoading(false))
    }
  }, [backtestId])

  return (
    <div className="min-h-screen bg-fintech-dark py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h1 className="text-4xl font-bold text-white mb-2">Trade Execution Log</h1>
        <p className="text-slate-400 mb-8">All executed trades from the backtest</p>

        {!backtestId ? (
          <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg text-center">
            <p className="text-slate-400 mb-4">Run a backtest from the Dashboard to view trades.</p>
            <a
              href="/"
              className="inline-block px-4 py-2 bg-fintech-accent hover:bg-blue-600 text-white rounded transition"
            >
              Go to Dashboard
            </a>
          </div>
        ) : (
          <div className="bg-slate-800 border border-slate-700 rounded-lg overflow-hidden">
            <div className="p-6 border-b border-slate-700">
              <div className="flex justify-between items-center">
                <div>
                  <p className="text-slate-400 text-sm">Total Trades</p>
                  <p className="text-2xl font-bold text-white">{trades?.length || 0}</p>
                </div>
                <div className="text-right">
                  <p className="text-slate-400 text-sm">Win Trades</p>
                  <p className="text-2xl font-bold text-fintech-success">
                    {trades ? trades.filter((t) => t.side.toUpperCase() === 'BUY').length : 0}
                  </p>
                </div>
              </div>
            </div>
            <div className="p-6">
              <TradesTable trades={trades || undefined} loading={loading} />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
