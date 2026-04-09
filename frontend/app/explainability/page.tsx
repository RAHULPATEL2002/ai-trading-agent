'use client'

import { useState, useEffect } from 'react'
import { useSearchParams } from 'next/navigation'
import type { Rationale } from '@/types'
import { api } from '@/services/api'
import { RationalesView } from '@/components/RationalesView'

export default function Explainability() {
  const searchParams = useSearchParams()
  const backtestId = searchParams.get('backtest_id')
  const [rationales, setRationales] = useState<Rationale[] | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (backtestId) {
      setLoading(true)
      api
        .getRationales(backtestId)
        .then(setRationales)
        .finally(() => setLoading(false))
    }
  }, [backtestId])

  return (
    <div className="min-h-screen bg-fintech-dark py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <h1 className="text-4xl font-bold text-white mb-2">Agent Explainability</h1>
        <p className="text-slate-400 mb-8">LLM agent reasoning and decision rationales</p>

        {!backtestId ? (
          <div className="p-6 bg-slate-800 border border-slate-700 rounded-lg text-center">
            <p className="text-slate-400 mb-4">Run a backtest from the Dashboard to view agent rationales.</p>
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
              <h2 className="text-xl font-semibold text-white mb-4">Overview</h2>
              <p className="text-slate-400 mb-4">
                The LLM agent evaluates market conditions and produces actionable trading signals. Each decision
                below shows the reasoning and confidence level assigned by the agent.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-sm">
                <div className="p-3 bg-slate-700/50 rounded">
                  <p className="text-slate-400 mb-1">Total Decisions</p>
                  <p className="text-xl font-bold text-white">{rationales?.length || 0}</p>
                </div>
                <div className="p-3 bg-slate-700/50 rounded">
                  <p className="text-slate-400 mb-1">Avg Confidence</p>
                  <p className="text-xl font-bold text-fintech-accent">
                    {rationales
                      ? ((rationales.reduce((sum, r) => sum + r.confidence, 0) / rationales.length) * 100).toFixed(0)
                      : '0'}
                    %
                  </p>
                </div>
                <div className="p-3 bg-slate-700/50 rounded">
                  <p className="text-slate-400 mb-1">Buy Signals</p>
                  <p className="text-xl font-bold text-fintech-success">
                    {rationales?.filter((r) => r.action === 'BUY').length || 0}
                  </p>
                </div>
              </div>
            </div>

            <div>
              <h2 className="text-xl font-semibold text-white mb-4">Decision Sequence</h2>
              <RationalesView rationales={rationales || undefined} loading={loading} />
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
