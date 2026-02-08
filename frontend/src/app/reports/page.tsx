'use client'

import { useState } from 'react'
import { cn, formatDate } from '@/lib/utils'
import { FileBarChart, Download, Plus, Clock, CheckCircle, Loader2 } from 'lucide-react'

const DEMO_REPORTS = [
  { id: 1, title: 'SOC 2 Type I - Q4 2025', framework: 'soc2', report_type: 'comprehensive', status: 'completed', compliance_score: 72, control_count: 14, passed_controls: 9, failed_controls: 3, generated_at: new Date(Date.now() - 86400000).toISOString() },
  { id: 2, title: 'SOC 2 Type I - Q3 2025', framework: 'soc2', report_type: 'comprehensive', status: 'completed', compliance_score: 65, control_count: 14, passed_controls: 8, failed_controls: 4, generated_at: new Date(Date.now() - 7776000000).toISOString() },
  { id: 3, title: 'SOC 2 Summary - January 2026', framework: 'soc2', report_type: 'summary', status: 'completed', compliance_score: 78, control_count: 14, passed_controls: 10, failed_controls: 2, generated_at: new Date(Date.now() - 604800000).toISOString() },
]

export default function ReportsPage() {
  const [generating, setGenerating] = useState(false)

  const handleGenerate = () => {
    setGenerating(true)
    setTimeout(() => setGenerating(false), 3000)
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Audit Reports</h1>
          <p className="text-sm text-gray-500 mt-1">Generate and download compliance audit reports.</p>
        </div>
        <button
          onClick={handleGenerate}
          disabled={generating}
          className="flex items-center gap-2 px-4 py-2 bg-brand-600 text-white rounded-lg hover:bg-brand-700 transition-colors text-sm font-medium disabled:opacity-50"
        >
          {generating ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
          {generating ? 'Generating...' : 'Generate Report'}
        </button>
      </div>

      {/* Reports List */}
      <div className="space-y-4">
        {DEMO_REPORTS.map((report) => (
          <div key={report.id} className="bg-white rounded-xl border border-gray-200 p-6 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-4">
                <div className="p-3 rounded-xl bg-brand-50">
                  <FileBarChart className="h-6 w-6 text-brand-600" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{report.title}</h3>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-blue-100 text-blue-800 uppercase">
                      {report.framework}
                    </span>
                    <span className="text-xs text-gray-500 capitalize">{report.report_type}</span>
                    <span className="text-xs text-gray-400 flex items-center gap-1">
                      <Clock className="h-3 w-3" />
                      {formatDate(report.generated_at)}
                    </span>
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-1.5">
                  <CheckCircle className="h-4 w-4 text-green-500" />
                  <span className="text-xs text-gray-600 capitalize">{report.status}</span>
                </div>
                <button className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-brand-700 bg-brand-50 rounded-lg hover:bg-brand-100 transition-colors">
                  <Download className="h-3.5 w-3.5" />
                  Download PDF
                </button>
                <button className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-gray-600 bg-gray-100 rounded-lg hover:bg-gray-200 transition-colors">
                  <Download className="h-3.5 w-3.5" />
                  JSON
                </button>
              </div>
            </div>

            {/* Report Stats */}
            <div className="mt-5 grid grid-cols-4 gap-4 pt-4 border-t border-gray-100">
              <div>
                <p className="text-xs text-gray-500">Compliance Score</p>
                <p className={cn(
                  'text-2xl font-bold mt-0.5',
                  report.compliance_score >= 80 ? 'text-green-600' : report.compliance_score >= 60 ? 'text-yellow-600' : 'text-red-600'
                )}>
                  {report.compliance_score}%
                </p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Total Controls</p>
                <p className="text-2xl font-bold text-gray-900 mt-0.5">{report.control_count}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Passed</p>
                <p className="text-2xl font-bold text-green-600 mt-0.5">{report.passed_controls}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500">Failed</p>
                <p className="text-2xl font-bold text-red-600 mt-0.5">{report.failed_controls}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
