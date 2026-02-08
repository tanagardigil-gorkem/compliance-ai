'use client'

import { useState } from 'react'
import { cn, getCategoryLabel, getCategoryIcon, getStatusColor, formatDate } from '@/lib/utils'
import { Shield, Filter, ChevronRight } from 'lucide-react'

const DEMO_CONTROLS = [
  { id: 1, name: 'MFA Enforcement', description: 'All users must have MFA enabled', category: 'access_control', control_id: 'AC-1', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 2, name: 'SSO Configuration', description: 'Single Sign-On must be configured for all applications', category: 'access_control', control_id: 'AC-2', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 3, name: 'Password Policy', description: 'Strong password policy must be enforced', category: 'access_control', control_id: 'AC-3', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 4, name: 'Access Reviews', description: 'Quarterly access reviews must be conducted', category: 'access_control', control_id: 'AC-4', status: 'fail', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 5, name: 'Branch Protection', description: 'Default branches must have protection rules enabled', category: 'change_management', control_id: 'CM-1', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 6, name: 'PR Approval Required', description: 'Pull requests must require at least one approval', category: 'change_management', control_id: 'CM-2', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 7, name: 'Code Review Policy', description: 'All code changes must be reviewed before merge', category: 'change_management', control_id: 'CM-3', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 8, name: 'Vulnerability Scanning', description: 'Automated vulnerability scanning on all repositories', category: 'vulnerability_management', control_id: 'VM-1', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 9, name: 'Critical Vuln Remediation', description: 'Critical vulnerabilities must be remediated within 7 days', category: 'vulnerability_management', control_id: 'VM-2', status: 'fail', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 10, name: 'Dependency Updates', description: 'Dependencies must be updated within 30 days of patch release', category: 'vulnerability_management', control_id: 'VM-3', status: 'unknown', last_assessed_at: null, framework: 'soc2' },
  { id: 11, name: 'S3 Buckets Private', description: 'All S3 buckets must block public access', category: 'infrastructure_security', control_id: 'IS-1', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 12, name: 'S3 Encryption', description: 'All S3 buckets must have server-side encryption enabled', category: 'infrastructure_security', control_id: 'IS-2', status: 'pass', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 13, name: 'CloudTrail Enabled', description: 'AWS CloudTrail must be enabled in all regions', category: 'infrastructure_security', control_id: 'IS-3', status: 'fail', last_assessed_at: new Date().toISOString(), framework: 'soc2' },
  { id: 14, name: 'IAM Least Privilege', description: 'IAM roles must follow least privilege principle', category: 'infrastructure_security', control_id: 'IS-4', status: 'unknown', last_assessed_at: null, framework: 'soc2' },
]

const CATEGORIES = [
  { value: '', label: 'All Categories' },
  { value: 'access_control', label: 'Access Control' },
  { value: 'change_management', label: 'Change Management' },
  { value: 'vulnerability_management', label: 'Vulnerability Management' },
  { value: 'infrastructure_security', label: 'Infrastructure Security' },
]

const STATUSES = [
  { value: '', label: 'All Statuses' },
  { value: 'pass', label: 'Pass' },
  { value: 'fail', label: 'Fail' },
  { value: 'unknown', label: 'Unknown' },
]

export default function ControlsPage() {
  const [categoryFilter, setCategoryFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')

  const filteredControls = DEMO_CONTROLS.filter((control) => {
    if (categoryFilter && control.category !== categoryFilter) return false
    if (statusFilter && control.status !== statusFilter) return false
    return true
  })

  const grouped = filteredControls.reduce((acc, control) => {
    if (!acc[control.category]) acc[control.category] = []
    acc[control.category].push(control)
    return acc
  }, {} as Record<string, typeof DEMO_CONTROLS>)

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Controls</h1>
          <p className="text-sm text-gray-500 mt-1">
            {filteredControls.length} controls across {Object.keys(grouped).length} categories
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex gap-3">
        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-gray-400" />
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="text-sm border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-brand-500"
          >
            {CATEGORIES.map((cat) => (
              <option key={cat.value} value={cat.value}>{cat.label}</option>
            ))}
          </select>
        </div>
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="text-sm border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-brand-500"
        >
          {STATUSES.map((s) => (
            <option key={s.value} value={s.value}>{s.label}</option>
          ))}
        </select>
      </div>

      {/* Controls by Category */}
      {Object.entries(grouped).map(([category, controls]) => (
        <div key={category} className="bg-white rounded-xl border border-gray-200">
          <div className="px-6 py-4 border-b border-gray-200 flex items-center gap-3">
            <span className="text-xl">{getCategoryIcon(category)}</span>
            <h2 className="text-lg font-semibold text-gray-900">{getCategoryLabel(category)}</h2>
            <span className="text-sm text-gray-500">({controls.length} controls)</span>
          </div>
          <div className="divide-y divide-gray-100">
            {controls.map((control) => (
              <div
                key={control.id}
                className="px-6 py-4 flex items-center justify-between hover:bg-gray-50 transition-colors cursor-pointer"
              >
                <div className="flex items-center gap-4 flex-1">
                  <span className={cn('text-xs font-mono font-bold px-2 py-1 rounded', getStatusColor(control.status))}>
                    {control.control_id}
                  </span>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{control.name}</p>
                    <p className="text-xs text-gray-500">{control.description}</p>
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <span className={cn('text-xs font-medium px-2.5 py-1 rounded-full capitalize', getStatusColor(control.status))}>
                    {control.status}
                  </span>
                  <span className="text-xs text-gray-400">
                    {control.last_assessed_at ? formatDate(control.last_assessed_at) : 'Not assessed'}
                  </span>
                  <ChevronRight className="h-4 w-4 text-gray-400" />
                </div>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
