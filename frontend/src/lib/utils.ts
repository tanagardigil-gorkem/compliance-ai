import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDate(dateString: string | null): string {
  if (!dateString) return 'Never'
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function getScoreColor(score: number): string {
  if (score >= 80) return 'text-green-600'
  if (score >= 60) return 'text-yellow-600'
  if (score >= 40) return 'text-orange-600'
  return 'text-red-600'
}

export function getScoreBgColor(score: number): string {
  if (score >= 80) return 'bg-green-100 text-green-800'
  if (score >= 60) return 'bg-yellow-100 text-yellow-800'
  if (score >= 40) return 'bg-orange-100 text-orange-800'
  return 'bg-red-100 text-red-800'
}

export function getStatusColor(status: string): string {
  switch (status) {
    case 'pass':
      return 'bg-green-100 text-green-800'
    case 'fail':
      return 'bg-red-100 text-red-800'
    case 'unknown':
      return 'bg-gray-100 text-gray-800'
    default:
      return 'bg-gray-100 text-gray-800'
  }
}

export function getCategoryLabel(category: string): string {
  const labels: Record<string, string> = {
    access_control: 'Access Control',
    change_management: 'Change Management',
    vulnerability_management: 'Vulnerability Management',
    infrastructure_security: 'Infrastructure Security',
  }
  return labels[category] || category
}

export function getCategoryIcon(category: string): string {
  const icons: Record<string, string> = {
    access_control: '🔐',
    change_management: '🔄',
    vulnerability_management: '🛡️',
    infrastructure_security: '☁️',
  }
  return icons[category] || '📋'
}
