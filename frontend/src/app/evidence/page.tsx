'use client'

import { useState } from 'react'
import { cn, formatDate, getStatusColor } from '@/lib/utils'
import { FileText, Download, Eye, Filter } from 'lucide-react'

const DEMO_EVIDENCE = [
  { id: 1, title: 'GitHub Branch Protection - main-api', control_id: 'CM-1', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 120000).toISOString(), integration: 'GitHub' },
  { id: 2, title: 'GitHub Branch Protection - web-app', control_id: 'CM-1', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 120000).toISOString(), integration: 'GitHub' },
  { id: 3, title: 'Google Workspace MFA Enforcement', control_id: 'AC-1', evidence_type: 'api_response', is_compliant: true, compliance_score: 95, collected_at: new Date(Date.now() - 3600000).toISOString(), integration: 'Google Workspace' },
  { id: 4, title: 'S3 Bucket Config - production-assets', control_id: 'IS-1', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 7200000).toISOString(), integration: 'AWS' },
  { id: 5, title: 'S3 Bucket Config - logs-backup', control_id: 'IS-1', evidence_type: 'api_response', is_compliant: false, compliance_score: 40, collected_at: new Date(Date.now() - 7200000).toISOString(), integration: 'AWS' },
  { id: 6, title: 'IAM Users MFA Status', control_id: 'AC-1', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 18000000).toISOString(), integration: 'AWS' },
  { id: 7, title: 'CloudTrail Configuration', control_id: 'IS-3', evidence_type: 'api_response', is_compliant: false, compliance_score: 70, collected_at: new Date(Date.now() - 18000000).toISOString(), integration: 'AWS' },
  { id: 8, title: 'Snyk Vulnerability Scan Results', control_id: 'VM-1', evidence_type: 'api_response', is_compliant: false, compliance_score: 55, collected_at: new Date(Date.now() - 86400000).toISOString(), integration: 'Snyk' },
  { id: 9, title: 'PR Approval Policy - main-api', control_id: 'CM-2', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 120000).toISOString(), integration: 'GitHub' },
  { id: 10, title: 'Google Workspace User Directory', control_id: 'AC-2', evidence_type: 'api_response', is_compliant: true, compliance_score: 100, collected_at: new Date(Date.now() - 3600000).toISOString(), integration: 'Google Workspace' },
]

const INTEGRATIONS_FILTER = ['All', 'GitHub', 'Google Workspace', 'AWS', 'Snyk']

export default function EvidencePage() {
  const [integrationFilter, setIntegrationFilter] = useState('All')
  const [complianceFilter, setComplianceFilter] = useState<string>('all')
  const [selectedEvidence, setSelectedEvidence] = useState<number | null>(null)

  const filtered = DEMO_EVIDENCE.filter((ev) => {
    if (integrationFilter !== 'All' && ev.integration !== integrationFilter) return false
    if (complianceFilter === 'compliant' && !ev.is_compliant) return false
    if (complianceFilter === 'non_compliant' && ev.is_compliant) return false
    return true
  })

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Evidence</h1>
          <p className="text-sm text-gray-500 mt-1">
            {filtered.length} evidence records collected from {new Set(DEMO_EVIDENCE.map(e => e.integration)).size} integrations
          </p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium">
          <Download className="h-4 w-4" />
          Export All
        </button>
      </div>

      {/* Filters */}
      <div className="flex gap-3 items-center">
        <Filter className="h-4 w-4 text-gray-400" />
        <div className="flex gap-2">
          {INTEGRATIONS_FILTER.map((name) => (
            <button
              key={name}
              onClick={() => setIntegrationFilter(name)}
              className={cn(
                'px-3 py-1.5 text-xs font-medium rounded-lg transition-colors',
                integrationFilter === name
                  ? 'bg-brand-600 text-white'
                  : 'bg-white border border-gray-300 text-gray-600 hover:bg-gray-50'
              )}
            >
              {name}
            </button>
          ))}
        </div>
        <div className="border-l border-gray-300 pl-3">
          <select
            value={complianceFilter}
            onChange={(e) => setComplianceFilter(e.target.value)}
            className="text-xs border border-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-brand-500"
          >
            <option value="all">All Status</option>
            <option value="compliant">Compliant</option>
            <option value="non_compliant">Non-Compliant</option>
          </select>
        </div>
      </div>

      {/* Evidence Table */}
      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="bg-gray-50 border-b border-gray-200">
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Evidence</th>
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Control</th>
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Integration</th>
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Score</th>
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Status</th>
              <th className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Collected</th>
              <th className="text-right text-xs font-semibold text-gray-500 uppercase tracking-wider px-6 py-3">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {filtered.map((ev) => (
              <tr key={ev.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <FileText className="h-4 w-4 text-gray-400 flex-shrink-0" />
                    <span className="text-sm font-medium text-gray-900">{ev.title}</span>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span className="text-xs font-mono font-bold px-2 py-1 rounded bg-gray-100 text-gray-700">{ev.control_id}</span>
                </td>
                <td className="px-6 py-4">
                  <span className="text-sm text-gray-600">{ev.integration}</span>
                </td>
                <td className="px-6 py-4">
                  <div className="flex items-center gap-2">
                    <div className="w-16 bg-gray-200 rounded-full h-1.5">
                      <div
                        className={cn(
                          'h-1.5 rounded-full',
                          ev.compliance_score >= 80 ? 'bg-green-500' : ev.compliance_score >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                        )}
                        style={{ width: `${ev.compliance_score}%` }}
                      />
                    </div>
                    <span className="text-xs font-medium text-gray-600">{ev.compliance_score}%</span>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span className={cn('text-xs font-medium px-2.5 py-1 rounded-full', ev.is_compliant ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800')}>
                    {ev.is_compliant ? 'Compliant' : 'Non-Compliant'}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <span className="text-xs text-gray-500">{formatDate(ev.collected_at)}</span>
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <button
                      onClick={() => setSelectedEvidence(selectedEvidence === ev.id ? null : ev.id)}
                      className="p-1.5 text-gray-400 hover:text-brand-600 rounded-lg hover:bg-brand-50 transition-colors"
                    >
                      <Eye className="h-4 w-4" />
                    </button>
                    <button className="p-1.5 text-gray-400 hover:text-brand-600 rounded-lg hover:bg-brand-50 transition-colors">
                      <Download className="h-4 w-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
