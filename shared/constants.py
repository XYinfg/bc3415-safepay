# Canonical Reason Taxonomy
CANONICAL_REASONS = {
    "NEW_PAYEE": "First time paying this person/account",
    "AMOUNT_OUTLIER": "Amount is unusually high for you",
    "COP_NO_MATCH": "Name doesn't match the account",
    "COP_CLOSE_MATCH": "Name may not match the account",
    "NEW_DEVICE": "You're on an unrecognized device",
    "OFF_HOURS": "Unusual time for transfers",
    "SCAM_LANGUAGE": "Transfer note contains risky language (e.g., 'urgent', 'investment')"
}

# Vendor to Canonical Reason Mapping
VENDOR_REASON_MAPPING = {
    "FICO_FALCON::NEW_ACCOUNT": "NEW_PAYEE",
    "FICO_FALCON::AMT_DEVIATION": "AMOUNT_OUTLIER",
    "FICO_FALCON::AMT_ELEVATED": "AMOUNT_OUTLIER",
    "FICO_FALCON::FIRST_PAYMENT": "NEW_PAYEE",
    "ACTIMIZE::BENEFICIARY_AGE_LT_1D": "NEW_PAYEE",
    "ACTIMIZE::AMOUNT_OUTLIER_3X": "AMOUNT_OUTLIER",
    "ACTIMIZE::AMOUNT_OUTLIER_2X": "AMOUNT_OUTLIER",
    "ACTIMIZE::MEMO_RISK_LANGUAGE": "SCAM_LANGUAGE",
    "ACTIMIZE::AMOUNT_EXTREME": "AMOUNT_OUTLIER",
    "FEATURESPACE::BEHAV_DEV_NEW_DEVICE": "NEW_DEVICE",
    "FEATURESPACE::BEHAV_DEV_AMOUNT": "AMOUNT_OUTLIER",
    "FEATURESPACE::BEHAV_DEV_AMOUNT_MINOR": "AMOUNT_OUTLIER",
    "FEATURESPACE::BEHAV_DEV_TIME": "OFF_HOURS",
    "FEATURESPACE::BEHAV_DEV_COMBINED": "AMOUNT_OUTLIER",
    "VISA_AA::ENTITY_RISK_HIGH": "AMOUNT_OUTLIER",
    "VISA_AA::ENTITY_RISK_MEDIUM": "AMOUNT_OUTLIER",
    "VISA_AA::NEW_ENTITY": "NEW_PAYEE",
    "MC_DI::LOCATION_MISMATCH": "OFF_HOURS",
    "MC_DI::TIME_MISMATCH": "OFF_HOURS",
    "MC_DI::DEVICE_MISMATCH": "NEW_DEVICE",
    "MC_DI::SUSPICIOUS_HOUR": "OFF_HOURS",
    "DEVICE_INTEL::NEW_DEVICE": "NEW_DEVICE",
    "DEVICE_INTEL::NEW_DEVICE_OFF_HOURS": "OFF_HOURS",
    "DEVICE_INTEL::OFF_HOURS": "OFF_HOURS",
    "COP::NO_MATCH": "COP_NO_MATCH",
    "COP::CLOSE_MATCH": "COP_CLOSE_MATCH",
    "MEMO::SCAM_KEYWORDS": "SCAM_LANGUAGE"
}

# Risk Tiers
RISK_TIER_HIGH = "HIGH"
RISK_TIER_MEDIUM = "MEDIUM"
RISK_TIER_LOW = "LOW"

# Payment Statuses
PAYMENT_STATUS_QUOTED = "QUOTED"
PAYMENT_STATUS_EXECUTED = "EXECUTED"
PAYMENT_STATUS_CANCELLED = "CANCELLED"

# CoP Results
COP_MATCH = "MATCH"
COP_CLOSE_MATCH = "CLOSE_MATCH"
COP_NO_MATCH = "NO_MATCH"
COP_NA = "N/A"

# Scam Keywords
SCAM_KEYWORDS = [
    "urgent", "urgently", "emergency",
    "investment", "invest", "crypto", "cryptocurrency", "bitcoin",
    "refund", "reimbursement",
    "police", "case", "legal action",
    "recovery", "recover funds",
    "tax", "hmrc", "irs",
    "lottery", "prize", "won",
    "suspended account", "verify account"
]

# Default Thresholds
DEFAULT_THRESHOLD_HIGH = 0.75
DEFAULT_THRESHOLD_MEDIUM = 0.45

# CTA Types
CTA_COOL_OFF_120S = "COOL_OFF_120S"
CTA_CALL_BACK = "CALL_BACK"
CTA_PROCEED_ANYWAY = "PROCEED_ANYWAY"
