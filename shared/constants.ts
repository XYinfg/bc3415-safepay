// Canonical Reason Taxonomy
export const CANONICAL_REASONS = {
  NEW_PAYEE: "First time paying this person/account",
  AMOUNT_OUTLIER: "Amount is unusually high for you",
  COP_NO_MATCH: "Name doesn't match the account",
  COP_CLOSE_MATCH: "Name may not match the account",
  NEW_DEVICE: "You're on an unrecognized device",
  OFF_HOURS: "Unusual time for transfers",
  SCAM_LANGUAGE: "Transfer note contains risky language (e.g., 'urgent', 'investment')"
} as const;

// Risk Tiers
export const RISK_TIER_HIGH = "HIGH";
export const RISK_TIER_MEDIUM = "MEDIUM";
export const RISK_TIER_LOW = "LOW";

export type RiskTier = typeof RISK_TIER_HIGH | typeof RISK_TIER_MEDIUM | typeof RISK_TIER_LOW;

// Payment Statuses
export const PAYMENT_STATUS_QUOTED = "QUOTED";
export const PAYMENT_STATUS_EXECUTED = "EXECUTED";
export const PAYMENT_STATUS_CANCELLED = "CANCELLED";

export type PaymentStatus =
  | typeof PAYMENT_STATUS_QUOTED
  | typeof PAYMENT_STATUS_EXECUTED
  | typeof PAYMENT_STATUS_CANCELLED;

// CoP Results
export const COP_MATCH = "MATCH";
export const COP_CLOSE_MATCH = "CLOSE_MATCH";
export const COP_NO_MATCH = "NO_MATCH";
export const COP_NA = "N/A";

export type CopResult =
  | typeof COP_MATCH
  | typeof COP_CLOSE_MATCH
  | typeof COP_NO_MATCH
  | typeof COP_NA;

// CTA Types
export const CTA_COOL_OFF_120S = "COOL_OFF_120S";
export const CTA_CALL_BACK = "CALL_BACK";
export const CTA_PROCEED_ANYWAY = "PROCEED_ANYWAY";

export type CtaType =
  | typeof CTA_COOL_OFF_120S
  | typeof CTA_CALL_BACK
  | typeof CTA_PROCEED_ANYWAY;

// Types for API responses
export interface Beneficiary {
  id: string;
  name: string;
  acct_ref: string;
  phone?: string;
}

export interface RiskMessage {
  title: string;
  body: string;
  chips: string[];
}

export interface RiskPayload {
  tier: RiskTier;
  score: number;
  message: RiskMessage;
  ctas: CtaType[];
}

export interface PaymentQuoteRequest {
  user_id: string;
  beneficiary: {
    id: string;
    name: string;
    acct_ref?: string;
  };
  amount: number;
  currency: string;
  memo?: string;
  device?: {
    fingerprint: string;
    seen_before: boolean;
  };
}

export interface PaymentQuoteResponse {
  quote_id: string;
  fees: number;
  risk: RiskPayload | null;
}

export interface PaymentExecuteRequest {
  quote_id: string;
}

export interface PaymentExecuteResponse {
  payment_id: string;
  status: PaymentStatus;
}

export interface CopilotAskRequest {
  question: string;
  region?: string;
}

export interface Citation {
  title: string;
  url: string;
}

export interface CopilotAskResponse {
  answer: string;
  citations: Citation[];
}

export interface ClientEventRequest {
  event: string;
  payment_id?: string;
  meta?: Record<string, any>;
}
