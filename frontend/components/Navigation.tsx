'use client'

import Link from 'next/link'

export function Navigation() {
  return (
    <nav className="bg-fintech-darker border-b border-slate-700 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center gap-8">
            <Link href="/" className="flex items-center gap-2">
              <div className="w-8 h-8 bg-fintech-accent rounded-lg flex items-center justify-center">
                <span className="text-white font-bold">T</span>
              </div>
              <span className="text-white font-bold text-lg hidden sm:inline">
                Trading Platform
              </span>
            </Link>
            <div className="hidden md:flex gap-6">
              <Link
                href="/"
                className="text-slate-300 hover:text-white transition px-3 py-2 text-sm font-medium"
              >
                Dashboard
              </Link>
              <Link
                href="/performance"
                className="text-slate-300 hover:text-white transition px-3 py-2 text-sm font-medium"
              >
                Performance
              </Link>
              <Link
                href="/trades"
                className="text-slate-300 hover:text-white transition px-3 py-2 text-sm font-medium"
              >
                Trades
              </Link>
              <Link
                href="/explainability"
                className="text-slate-300 hover:text-white transition px-3 py-2 text-sm font-medium"
              >
                Explainability
              </Link>
            </div>
          </div>
          <div className="text-slate-300 text-xs sm:text-sm">
            Demo • No Auth
          </div>
        </div>
      </div>
    </nav>
  )
}
