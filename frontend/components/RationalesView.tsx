'use client'

import type { Rationale } from '@/types'

interface RationalesViewProps {
  rationales?: Rationale[]
  loading?: boolean
}

export function RationalesView({ rationales, loading = false }: RationalesViewProps) {
  if (loading) {
    return (
      <div className="space-y-3">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="p-4 bg-slate-800 rounded border border-slate-700 animate-pulse">
            <div className="h-4 bg-slate-700 rounded mb-2 w-32"></div>
            <div className="h-3 bg-slate-700 rounded w-full"></div>
          </div>
        ))}
      </div>
    )
  }

  if (!rationales || rationales.length === 0) {
    return (
      <div className="text-center py-8">
        <p className="text-slate-400">No rationales available</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {rationales.slice(0, 10).map((rationale, idx) => (
        <div key={idx} className="p-4 bg-slate-800 border border-slate-700 rounded-lg">
          <div className="flex items-start justify-between mb-2">
            <div className="flex items-center gap-3">
              <span className="text-sm font-semibold text-white">{rationale.symbol}</span>
              <span
                className={`px-2 py-1 rounded text-xs font-semibold ${
                  rationale.action === 'BUY'
                    ? 'bg-fintech-success/20 text-fintech-success'
                    : 'bg-fintech-danger/20 text-fintech-danger'
                }`}
              >
                {rationale.action}
              </span>
            </div>
            <div className="text-xs text-slate-400">
              {new Date(rationale.timestamp).toLocaleString()}
            </div>
          </div>

          <div className="mb-2 text-sm text-slate-300">{rationale.reasoning}</div>

          <div className="flex gap-4 text-xs">
            <div>
              <span className="text-slate-400">Confidence:</span>
              <span className="ml-2 text-fintech-accent font-semibold">
                {(rationale.confidence * 100).toFixed(0)}%
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
