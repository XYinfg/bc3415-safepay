// Beneficiary types
export interface Beneficiary {
  id: string;
  user_id: string;
  name: string;
  acct_ref: string;
  phone?: string;
  created_at?: string;
}

// Payment request/response types
export interface QuoteRequest {
  user_id: string;
  beneficiary: {
    id?: string;
    name: string;
    acct_ref: string;
  };
  amount: number;
  currency: string;
  memo?: string;
  device?: {
    fingerprint: string;
    ip_address?: string;
    user_agent?: string;
  };
}

export interface RiskInterventionMessage {
  title: string;
  body: string;
  chips: string[];
}

export interface RiskIntervention {
  message: RiskInterventionMessage;
  ctas: string[];
  policy_version: string;
}

export interface RiskPayload {
  tier: 'HIGH' | 'MEDIUM' | 'LOW';
  score: number;
  canonical_reasons: string[];
  cop_result: string;
  explanation: string;
  latency_ms: number;
  intervention?: RiskIntervention | null;
  vendor_sources?: Array<{
    vendor: string;
    score: number;
    reasons: string[];
    latency_ms: number;
  }>;
  features?: Record<string, any>;
  policy_version?: string;
}

export interface QuoteResponse {
  quote_id: string;
  fees: string;
  risk: RiskPayload;
}

export interface ExecuteRequest {
  quote_id: string;
}

export interface ExecuteResponse {
  payment_id: string;
  status: string;
  executed_at: string;
}

// Copilot types
export interface CopilotRequest {
  question: string;
  region?: string;
}

export interface CopilotCitation {
  title: string;
  url: string;
}

export interface CopilotResponse {
  answer: string;
  citations: CopilotCitation[];
}

// Event types
export interface ClientEventRequest {
  event: string;
  payment_id?: string;
  meta?: Record<string, any>;
}

// User types
export interface User {
  id: string;
  name: string;
  email: string;
}
