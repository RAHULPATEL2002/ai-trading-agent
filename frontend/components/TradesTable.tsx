'use client'

import type { Trade } from '@/types'

interface TradesTableProps {
  trades?: Trade[]
  loading?: boolean
}

export function TradesTable({ trades, loading = false }: TradesTableProps) {
  if (loading) {
    return (
      <div className="space-y-2">
        {[...Array(5)].map((_, i) => (
          <div key={i} className="h-12 bg-slate-800 rounded animate-pulse border border-slate-700"></div>
        ))}
      </div>
    )
  }

  if (!trades || trades.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-slate-400">No trades executed</p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-700">
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Symbol</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Side</th>
            <th className="px-4 py-3 text-right font-semibold text-slate-300">Quantity</th>
            <th className="px-4 py-3 text-right font-semibold text-slate-300">Price</th>
            <th className="px-4 py-3 text-left font-semibold text-slate-300">Executed At</th>
          </tr>
        </thead>
        <tbody>
          {trades.slice(0, 20).map((trade, idx) => (
            <tr key={idx} className="border-b border-slate-800 hover:bg-slate-800/50 transition">
              <td className="px-4 py-3 font-medium text-white">{trade.symbol}</td>
              <td className="px-4 py-3">
                <span
                  className={`px-2 py-1 rounded text-xs font-semibold ${
                    trade.side.toUpperCase() === 'BUY'
                      ? 'bg-fintech-success/20 text-fintech-success'
                      : 'bg-fintech-danger/20 text-fintech-danger'
                  }`}
                >
                  {trade.side.toUpperCase()}
                </span>
              </td>
              <td className="px-4 py-3 text-right text-slate-300">{trade.quantity.toFixed(2)}</td>
              <td className="px-4 py-3 text-right text-slate-300">${trade.price.toFixed(2)}</td>
              <td className="px-4 py-3 text-slate-400 text-xs">
                {new Date(trade.executed_at).toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {trades.length > 20 && (
        <div className="p-3 text-center text-slate-400 text-sm border-t border-slate-700">
          Showing 20 of {trades.length} trades
        </div>
      )}
    </div>
  )
}
