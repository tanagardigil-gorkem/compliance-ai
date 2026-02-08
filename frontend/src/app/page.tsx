'use client'

import { useState, useEffect } from 'react'
import { ScoreCard } from '@/components/dashboard/score-card'
import { getCategoryLabel, getCategoryIcon, formatDate, cn, getScoreColor } from '@/lib/utils'
import { Shield, TrendingUp, AlertTriangle, CheckCircle, Clock, RefreshCw } from 'lucide-react'

// Demo data for MVP display
const DEMO_SCORE = {
  overall_score: 72,
  categories: {
    access_control: {
      score: 85,
      weight: 0.3,
      controls_total: 4,
      controls_passed: 3,
      controls_failed: 1,
      controls_unknown: 0,
      evidence_freshness: 'fresh',
    },
    change_management: {
      score: 90,
      weight: 0.25,
      controls_total: 3,
      controls_passed: 3,
      controls_failed: 0,
      controls_unknown: 0,
      evidence_freshness: 'fresh',
    },
    vulnerability_management: {
      score: 55,
      weight: 0.25,
      controls_total: 3,
      controls_passed: 1,
      controls_failed: 1,
      controls_unknown: 1,
      evidence_freshness: 'stale',
    },
    infrastructure_security: {
      score: 60,
      weight: 0.2,
      controls_total: 4,
      controls_passed: 2,
      controls_failed: 1,
      controls_unknown: 1,
      evidence_freshness: 'stale',
    },
  },
  total_controls: 14,
  passed_controls: 9,
  failed_controls: 3,
  unknown_controls: 2,
  last_assessed: new Date().toISOString(),
}

const RECENT_ACTIVITY = [
  { id: 1, action: 'Evidence collected', detail: 'GitHub branch protection scan completed', time: '2 minutes ago', type: 'success' },
  { id: 2, action: 'Control failed', detail: 'S3 bucket "logs-backup" is publicly accessible', time: '15 minutes ago', type: 'error' },
  { id: 3, action: 'Integration synced', detail: 'Google Workspace MFA status updated', time: '1 hour ago', type: 'success' },
  { id: 4, action: 'Report generated', detail: 'SOC 2 Type I audit report exported', time: '3 hours ago', type: 'info' },
  { id: 5, action: 'Control passed', detail: 'All IAM users have MFA enabled', time: '5 hours ago', type: 'success' },
]

export default function DashboardPage() {
  const [score, setScore] = useState(DEMO_SCORE)
  const [isRefreshing, setIsRefreshing] = useState(false)

  const handleRefresh = () => {
    setIsRefreshing(true)
    setTimeout(() => setIsRefreshing(false), 2000)
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Compliance Dashboard</h1>
          <p className="text-sm text-gray-500 mt-1">
            SOC 2 Type I - Last assessed: {formatDate(score.last_assessed)}
          </p>
        </div>
        <button
          onClick={handleRefresh}
          className="flex items-center gap-2 px-4 py-2 bg-brand-600 text-white rounded-lg hover:bg-brand-700 transition-colors text-sm font-medium"
        >
          <RefreshCw className={cn('h-4 w-4', isRefreshing && 'animate-spin')} />
          Refresh All
        </button>
      </div>

      {/* Overall Score Banner */}
      <div className="bg-white rounded-xl border border-gray-200 p-8">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <div className="relative">
              <svg className="w-32 h-32 transform -rotate-90">
                <circle cx="64" cy="64" r="56" stroke="#e5e7eb" strokeWidth="8" fill="none" />
                <circle
                  cx="64"
                  cy="64"
                  r="56"
                  stroke={score.overall_score >= 80 ? '#22c55e' : score.overall_score >= 60 ? '#eab308' : '#ef4444'}
                  strokeWidth="8"
                  fill="none"
                  strokeDasharray={`${(score.overall_score / 100) * 351.86} 351.86`}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="text-center">
                  <p className={cn('text-3xl font-bold', getScoreColor(score.overall_score))}>
                    {score.overall_score}
                  </p>
                  <p className="text-xs text-gray-500">Score</p>
                </div>
              </div>
            </div>
            <div>
              <h2 className="text-lg font-semibold text-gray-900">Overall Compliance Score</h2>
              <p className="text-sm text-gray-500 mt-1">Based on {score.total_controls} active controls across 4 categories</p>
              <div className="flex gap-4 mt-3">
                <div className="flex items-center gap-1.5">
                  <CheckCircle className="h-4 w-4 text-green-500" />
                  <span className="text-sm text-gray-700">{score.passed_controls} Passed</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <AlertTriangle className="h-4 w-4 text-red-500" />
                  <span className="text-sm text-gray-700">{score.failed_controls} Failed</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <Clock className="h-4 w-4 text-gray-400" />
                  <span className="text-sm text-gray-700">{score.unknown_controls} Unknown</span>
                </div>
              </div>
            </div>
          </div>
          <div className="hidden xl:flex items-center gap-2 text-sm text-gray-500">
            <TrendingUp className="h-4 w-4 text-green-500" />
            <span>+5 points from last week</span>
          </div>
        </div>
      </div>

      {/* Category Score Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
        {Object.entries(score.categories).map(([key, cat]) => (
          <ScoreCard
            key={key}
            title={getCategoryLabel(key)}
            score={cat.score}
            icon={getCategoryIcon(key)}
            passed={cat.controls_passed}
            failed={cat.controls_failed}
            total={cat.controls_total}
            freshness={cat.evidence_freshness}
          />
        ))}
      </div>

      {/* Recent Activity */}
      <div className="bg-white rounded-xl border border-gray-200">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">Recent Activity</h3>
        </div>
        <div className="divide-y divide-gray-100">
          {RECENT_ACTIVITY.map((activity) => (
            <div key={activity.id} className="px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors">
              <div className="flex items-center gap-3">
                <div className={cn(
                  'h-2 w-2 rounded-full',
                  activity.type === 'success' && 'bg-green-500',
                  activity.type === 'error' && 'bg-red-500',
                  activity.type === 'info' && 'bg-blue-500',
                )} />
                <div>
                  <p className="text-sm font-medium text-gray-900">{activity.action}</p>
                  <p className="text-xs text-gray-500">{activity.detail}</p>
                </div>
              </div>
              <span className="text-xs text-gray-400">{activity.time}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
