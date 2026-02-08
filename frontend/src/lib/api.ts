const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const API_V1 = `${API_BASE_URL}/api/v1`;

async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_V1}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`);
  }

  return response.json();
}

export const api = {
  // Dashboard
  getComplianceScore: (orgId: number) =>
    fetchApi<ComplianceScore>(`/dashboard/score/${orgId}`),
  getControlDetail: (controlId: number, orgId: number) =>
    fetchApi<ControlDetail>(`/dashboard/control/${controlId}?organization_id=${orgId}`),

  // Controls
  getControls: (params?: { category?: string; status?: string }) => {
    const searchParams = new URLSearchParams();
    if (params?.category) searchParams.set('category', params.category);
    if (params?.status) searchParams.set('status', params.status);
    const query = searchParams.toString();
    return fetchApi<Control[]>(`/controls/${query ? `?${query}` : ''}`);
  },

  // Evidence
  getEvidence: (params?: { control_id?: number; organization_id?: number }) => {
    const searchParams = new URLSearchParams();
    if (params?.control_id) searchParams.set('control_id', String(params.control_id));
    if (params?.organization_id) searchParams.set('organization_id', String(params.organization_id));
    const query = searchParams.toString();
    return fetchApi<Evidence[]>(`/evidence/${query ? `?${query}` : ''}`);
  },

  // Integrations
  getIntegrations: (orgId?: number) => {
    const query = orgId ? `?organization_id=${orgId}` : '';
    return fetchApi<Integration[]>(`/integrations/${query}`);
  },
  syncIntegration: (integrationId: number) =>
    fetchApi<{ message: string }>(`/integrations/${integrationId}/sync`, { method: 'POST' }),

  // Reports
  getReports: (orgId?: number) => {
    const query = orgId ? `?organization_id=${orgId}` : '';
    return fetchApi<AuditReport[]>(`/reports/${query}`);
  },
  generateReport: (reportId: number) =>
    fetchApi<{ message: string }>(`/reports/${reportId}/generate`, { method: 'POST' }),
};

// Types
export interface ComplianceScore {
  overall_score: number;
  categories: Record<string, CategoryScore>;
  total_controls: number;
  passed_controls: number;
  failed_controls: number;
  unknown_controls: number;
  last_assessed: string | null;
}

export interface CategoryScore {
  score: number;
  weight: number;
  controls_total: number;
  controls_passed: number;
  controls_failed: number;
  controls_unknown: number;
  evidence_freshness: string;
}

export interface Control {
  id: number;
  name: string;
  description: string | null;
  category: string;
  framework: string;
  control_id: string;
  status: string;
  last_assessed_at: string | null;
  assessment_frequency: string;
  is_active: boolean;
  organization_id: number;
  created_at: string;
  updated_at: string | null;
}

export interface ControlDetail {
  control_id: number;
  name: string;
  description: string | null;
  category: string;
  framework: string;
  status: string;
  last_assessed_at: string | null;
  average_evidence_score: number;
  evidence_count: number;
  evidence: EvidenceSummary[];
}

export interface EvidenceSummary {
  id: number;
  title: string;
  evidence_type: string;
  is_compliant: boolean | null;
  compliance_score: number | null;
  collected_at: string | null;
  integration_id: number | null;
}

export interface Evidence {
  id: number;
  title: string;
  description: string | null;
  evidence_type: string;
  is_compliant: boolean | null;
  compliance_score: number | null;
  control_id: number;
  organization_id: number;
  integration_id: number | null;
  raw_data: Record<string, unknown> | null;
  processed_data: Record<string, unknown> | null;
  file_path: string | null;
  collected_at: string;
  expires_at: string | null;
  is_archived: boolean;
}

export interface Integration {
  id: number;
  name: string;
  display_name: string;
  is_active: boolean;
  is_configured: boolean;
  configuration: Record<string, unknown> | null;
  last_sync_at: string | null;
  sync_status: string;
  sync_error: string | null;
  organization_id: number;
  created_at: string;
  updated_at: string | null;
}

export interface AuditReport {
  id: number;
  title: string;
  description: string | null;
  framework: string;
  report_type: string;
  status: string;
  file_path: string | null;
  json_data: Record<string, unknown> | null;
  compliance_score: number | null;
  control_count: number | null;
  passed_controls: number | null;
  failed_controls: number | null;
  organization_id: number;
  generated_at: string;
  expires_at: string | null;
}
