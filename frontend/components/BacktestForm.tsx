'use client'

import { useState } from 'react'
import type { Strategy, BacktestRequest } from '@/types'

interface BacktestFormProps {
  strategy?: Strategy
  onSubmit: (request: BacktestRequest) => Promise<void>
  isLoading?: boolean
}

export function BacktestForm({ strategy, onSubmit, isLoading = false }: BacktestFormProps) {
  const [symbol, setSymbol] = useState('AAPL')
  const [timeframe, setTimeframe] = useState('1h')
  const [startDate, setStartDate] = useState('2023-01-01')
  const [endDate, setEndDate] = useState('2023-12-31')
  const [capital, setCapital] = useState('100000')
  const [error, setError] = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(null)

    if (!strategy) {
      setError('Please select a strategy first')
      return
    }

    try {
      await onSubmit({
        strategy_name: strategy.name,
        symbol,
        timeframe,
        start_date: startDate,
        end_date: endDate,
        starting_capital: parseFloat(capital),
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error')
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4 bg-slate-800 p-6 rounded-lg border border-slate-700">
      {error && (
        <div className="p-3 bg-red-900/20 border border-red-700 rounded text-red-300 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Symbol
          </label>
          <input
            type="text"
            value={symbol}
            onChange={(e) => setSymbol(e.target.value.toUpperCase())}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded text-white text-sm focus:outline-none focus:border-fintech-accent"
            placeholder="AAPL"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Timeframe
          </label>
          <select
            value={timeframe}
            onChange={(e) => setTimeframe(e.target.value)}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded text-white text-sm focus:outline-none focus:border-fintech-accent"
          >
            <option value="1m">1 minute</option>
            <option value="5m">5 minutes</option>
            <option value="15m">15 minutes</option>
            <option value="1h">1 hour</option>
            <option value="4h">4 hours</option>
            <option value="1d">1 day</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Start Date
          </label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded text-white text-sm focus:outline-none focus:border-fintech-accent"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-2">
            End Date
          </label>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded text-white text-sm focus:outline-none focus:border-fintech-accent"
          />
        </div>

        <div className="sm:col-span-2">
          <label className="block text-sm font-medium text-slate-300 mb-2">
            Starting Capital
          </label>
          <input
            type="number"
            value={capital}
            onChange={(e) => setCapital(e.target.value)}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded text-white text-sm focus:outline-none focus:border-fintech-accent"
            placeholder="100000"
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading || !strategy}
        className="w-full px-4 py-2 bg-fintech-accent hover:bg-blue-600 disabled:bg-slate-600 text-white font-medium rounded transition disabled:cursor-not-allowed"
      >
        {isLoading ? 'Running Backtest...' : 'Run Backtest'}
      </button>
    </form>
  )
}
