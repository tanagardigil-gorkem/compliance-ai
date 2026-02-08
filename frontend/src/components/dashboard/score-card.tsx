'use client'

import { cn, getScoreColor, getScoreBgColor } from '@/lib/utils'

interface ScoreCardProps {
  title: string
  score: number
  icon: string
  passed: number
  failed: number
  total: number
  freshness: string
}

export function ScoreCard({ title, score, icon, passed, failed, total, freshness }: ScoreCardProps) {
  const freshnessColors: Record<string, string> = {
    fresh: 'bg-green-100 text-green-700',
    stale: 'bg-yellow-100 text-yellow-700',
    expired: 'bg-red-100 text-red-700',
    none: 'bg-gray-100 text-gray-500',
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-shadow">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className="text-2xl">{icon}</span>
          <h3 className="text-sm font-semibold text-gray-700">{title}</h3>
        </div>
        <span className={cn('text-xs font-medium px-2.5 py-1 rounded-full', freshnessColors[freshness] || freshnessColors.none)}>
          {freshness}
        </span>
      </div>
      <div className="flex items-end justify-between">
        <div>
          <p className={cn('text-4xl font-bold', getScoreColor(score))}>{score}</p>
          <p className="text-xs text-gray-500 mt-1">out of 100</p>
        </div>
        <div className="flex gap-3 text-xs">
          <div className="text-center">
            <p className="font-semibold text-green-600">{passed}</p>
            <p className="text-gray-500">Pass</p>
          </div>
          <div className="text-center">
            <p className="font-semibold text-red-600">{failed}</p>
            <p className="text-gray-500">Fail</p>
          </div>
          <div className="text-center">
            <p className="font-semibold text-gray-600">{total}</p>
            <p className="text-gray-500">Total</p>
          </div>
        </div>
      </div>
      <div className="mt-4 w-full bg-gray-200 rounded-full h-2">
        <div
          className={cn(
            'h-2 rounded-full transition-all',
            score >= 80 ? 'bg-green-500' : score >= 60 ? 'bg-yellow-500' : score >= 40 ? 'bg-orange-500' : 'bg-red-500'
          )}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  )
}
