import type { Metadata } from 'next'
import { Navigation } from '@/components/Navigation'
import './globals.css'

export const metadata: Metadata = {
  title: 'Trading Dashboard',
  description: 'AI-powered trading platform with backtesting and agent explainability',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="bg-fintech-dark text-white">
        <Navigation />
        <main>{children}</main>
      </body>
    </html>
  )
}
