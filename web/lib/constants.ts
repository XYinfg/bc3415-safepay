// Risk tiers
export const RISK_TIERS = {
  LOW: 'LOW',
  MEDIUM: 'MEDIUM',
  HIGH: 'HIGH',
} as const;

// CTA types
export const CTA_TYPES = {
  COOL_OFF_120S: 'COOL_OFF_120S',
  CALL_BACK: 'CALL_BACK',
  PROCEED_ANYWAY: 'PROCEED_ANYWAY',
} as const;

export const CANONICAL_REASON_COPY: Record<string, string> = {
  NEW_PAYEE: 'New or unverified payee',
  AMOUNT_OUTLIER: 'Amount outside usual range',
  COP_NO_MATCH: "Name doesn't match the account",
  COP_CLOSE_MATCH: 'Name may not match the account',
  NEW_DEVICE: 'Unrecognized device',
  OFF_HOURS: 'Out-of-hours transfer',
  SCAM_LANGUAGE: 'Scam language detected',
};

// Event types
export const EVENT_TYPES = {
  SHOW_WARNING: 'SHOW_WARNING',
  CLICK_COOL_OFF: 'CLICK_COOL_OFF',
  CLICK_CALL_BACK: 'CLICK_CALL_BACK',
  CLICK_PROCEED: 'CLICK_PROCEED',
  START_COOL_OFF: 'START_COOL_OFF',
  COMPLETE_COOL_OFF: 'COMPLETE_COOL_OFF',
  CANCEL_COOL_OFF: 'CANCEL_COOL_OFF',
  CTA_CLICK: 'CTA_CLICK',
} as const;

// Demo user IDs (from seeded database)
export const DEMO_USERS = {
  ALICE: '7fc8c020-1c30-4601-8529-dd37e2a77cd7',
};
