'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { cn } from '@/lib/utils'
import {
  LayoutDashboard,
  Shield,
  Link2,
  FileText,
  FileBarChart,
  Settings,
} from 'lucide-react'

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Controls', href: '/controls', icon: Shield },
  { name: 'Integrations', href: '/integrations', icon: Link2 },
  { name: 'Evidence', href: '/evidence', icon: FileText },
  { name: 'Reports', href: '/reports', icon: FileBarChart },
  { name: 'Settings', href: '/settings', icon: Settings },
]

export function Sidebar() {
  const pathname = usePathname()

  return (
    <div className="hidden lg:flex lg:flex-shrink-0">
      <div className="flex w-64 flex-col">
        <div className="flex min-h-0 flex-1 flex-col border-r border-gray-200 bg-white">
          <div className="flex flex-1 flex-col overflow-y-auto pt-5 pb-4">
            <div className="flex flex-shrink-0 items-center px-4">
              <div className="flex items-center gap-2">
                <Shield className="h-8 w-8 text-brand-600" />
                <span className="text-xl font-bold text-gray-900">
                  ComplianceAI
                </span>
              </div>
            </div>
            <nav className="mt-8 flex-1 space-y-1 px-2">
              {navigation.map((item) => {
                const isActive = pathname === item.href
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    className={cn(
                      isActive
                        ? 'bg-brand-50 text-brand-700 border-brand-600'
                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900 border-transparent',
                      'group flex items-center px-3 py-2.5 text-sm font-medium rounded-lg border-l-4 transition-colors'
                    )}
                  >
                    <item.icon
                      className={cn(
                        isActive
                          ? 'text-brand-600'
                          : 'text-gray-400 group-hover:text-gray-500',
                        'mr-3 h-5 w-5 flex-shrink-0'
                      )}
                    />
                    {item.name}
                  </Link>
                )
              })}
            </nav>
          </div>
          <div className="flex flex-shrink-0 border-t border-gray-200 p-4">
            <div className="flex items-center">
              <div className="ml-3">
                <p className="text-xs font-medium text-gray-500">Plan</p>
                <p className="text-sm font-semibold text-brand-600">Free Tier</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
