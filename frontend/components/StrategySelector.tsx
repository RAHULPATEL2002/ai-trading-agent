'use client'

import { useState, useEffect } from 'react'
import type { Strategy } from '@/types'
import { api } from '@/services/api'

interface StrategySelectorProps {
  onSelect: (strategy: Strategy) => void
  selected?: Strategy
}

export function StrategySelector({ onSelect, selected }: StrategySelectorProps) {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api
      .getStrategies()
      .then(setStrategies)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="p-4 bg-slate-800 rounded-lg border border-slate-700">
        <p className="text-slate-300">Loading strategies...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-4 bg-red-900/20 rounded-lg border border-red-700">
        <p className="text-red-300">Failed to load strategies: {error}</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-white">Select Strategy</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {strategies.map((strategy) => (
          <button
            key={strategy.name}
            onClick={() => onSelect(strategy)}
            className={`p-4 rounded-lg border-2 transition text-left ${
              selected?.name === strategy.name
                ? 'border-fintech-accent bg-fintech-accent/10'
                : 'border-slate-700 bg-slate-800 hover:border-slate-600'
            }`}
          >
            <div className="font-semibold text-white mb-1">{strategy.name}</div>
            <div className="text-sm text-slate-400 mb-2">{strategy.description}</div>
            <div className="text-xs text-slate-500">{strategy.type}</div>
          </button>
        ))}
      </div>
    </div>
  )
}
