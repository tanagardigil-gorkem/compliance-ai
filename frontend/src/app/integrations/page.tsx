'use client'

import { useState } from 'react'
import { cn } from '@/lib/utils'
import { Github, Cloud, Shield, Bug, RefreshCw, CheckCircle, XCircle, Clock, ExternalLink } from 'lucide-react'

const INTEGRATIONS = [
  {
    id: 1,
    name: 'github',
    display_name: 'GitHub',
    description: 'Monitor branch protection, PR approvals, and repository security settings.',
    icon: Github,
    is_configured: true,
    is_active: true,
    sync_status: 'success',
    last_sync_at: new Date(Date.now() - 120000).toISOString(),
    controls: ['Branch Protection', 'PR Approval', 'Commit Signing'],
    color: 'bg-gray-900',
  },
  {
    id: 2,
    name: 'google_workspace',
    display_name: 'Google Workspace',
    description: 'Track MFA enforcement, user management, and access policies.',
    icon: Shield,
    is_configured: true,
    is_active: true,
    sync_status: 'success',
    last_sync_at: new Date(Date.now() - 3600000).toISOString(),
    controls: ['MFA Enforcement', 'User Management', 'Session Policy'],
    color: 'bg-blue-600',
  },
  {
    id: 3,
    name: 'aws',
    display_name: 'Amazon Web Services',
    description: 'Monitor S3 bucket configs, IAM roles, CloudTrail, and infrastructure security.',
    icon: Cloud,
    is_configured: false,
    is_active: false,
    sync_status: 'pending',
    last_sync_at: null,
    controls: ['S3 Private Buckets', 'IAM Least Privilege', 'CloudTrail Logging'],
    color: 'bg-orange-500',
  },
  {
    id: 4,
    name: 'snyk',
    display_name: 'Snyk',
    description: 'Vulnerability scanning and dependency monitoring for all projects.',
    icon: Bug,
    is_configured: false,
    is_active: false,
    sync_status: 'pending',
    last_sync_at: null,
    controls: ['Vulnerability Scanning', 'Project Monitoring', 'License Compliance'],
    color: 'bg-purple-600',
  },
]

function formatTimeAgo(dateString: string | null): string {
  if (!dateString) return 'Never'
  const diff = Date.now() - new Date(dateString).getTime()
  const minutes = Math.floor(diff / 60000)
  if (minutes < 60) return `${minutes}m ago`
  const hours = Math.floor(minutes / 60)
  if (hours < 24) return `${hours}h ago`
  return `${Math.floor(hours / 24)}d ago`
}

export default function IntegrationsPage() {
  const [syncing, setSyncing] = useState<string | null>(null)

  const handleSync = (name: string) => {
    setSyncing(name)
    setTimeout(() => setSyncing(null), 2000)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Integrations</h1>
        <p className="text-sm text-gray-500 mt-1">
          Connect your tools to automatically collect compliance evidence.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {INTEGRATIONS.map((integration) => {
          const Icon = integration.icon
          const isSyncing = syncing === integration.name

          return (
            <div
              key={integration.id}
              className={cn(
                'bg-white rounded-xl border border-gray-200 overflow-hidden hover:shadow-md transition-shadow',
                !integration.is_configured && 'opacity-80'
              )}
            >
              <div className="p-6">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-4">
                    <div className={cn('p-3 rounded-xl text-white', integration.color)}>
                      <Icon className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-gray-900">{integration.display_name}</h3>
                      <p className="text-sm text-gray-500 mt-0.5">{integration.description}</p>
                    </div>
                  </div>
                </div>

                <div className="mt-5 flex flex-wrap gap-2">
                  {integration.controls.map((control) => (
                    <span
                      key={control}
                      className="text-xs font-medium px-2.5 py-1 rounded-full bg-gray-100 text-gray-600"
                    >
                      {control}
                    </span>
                  ))}
                </div>
              </div>

              <div className="px-6 py-4 bg-gray-50 border-t border-gray-200 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  {integration.is_configured ? (
                    <>
                      <div className="flex items-center gap-1.5">
                        {integration.sync_status === 'success' ? (
                          <CheckCircle className="h-4 w-4 text-green-500" />
                        ) : integration.sync_status === 'error' ? (
                          <XCircle className="h-4 w-4 text-red-500" />
                        ) : (
                          <Clock className="h-4 w-4 text-gray-400" />
                        )}
                        <span className="text-xs text-gray-600 capitalize">{integration.sync_status}</span>
                      </div>
                      <span className="text-xs text-gray-400">
                        Last sync: {formatTimeAgo(integration.last_sync_at)}
                      </span>
                    </>
                  ) : (
                    <span className="text-xs text-gray-500">Not configured</span>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  {integration.is_configured ? (
                    <button
                      onClick={() => handleSync(integration.name)}
                      disabled={isSyncing}
                      className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-brand-700 bg-brand-50 rounded-lg hover:bg-brand-100 transition-colors disabled:opacity-50"
                    >
                      <RefreshCw className={cn('h-3.5 w-3.5', isSyncing && 'animate-spin')} />
                      {isSyncing ? 'Syncing...' : 'Sync Now'}
                    </button>
                  ) : (
                    <button className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-brand-600 rounded-lg hover:bg-brand-700 transition-colors">
                      <ExternalLink className="h-3.5 w-3.5" />
                      Connect
                    </button>
                  )}
                </div>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
