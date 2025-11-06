import pytest

from app.services.cop_proxy import CopResult
from app.services.decision_engine import DecisionEngine
from app.services.vendor_adapters import VendorScore


@pytest.mark.parametrize(
    ("vendor", "reason", "expected"),
    [
        ("FICO_FALCON", "FICO_FALCON::FIRST_PAYMENT", "NEW_PAYEE"),
        ("FICO_FALCON", "FICO_FALCON::AMT_ELEVATED", "AMOUNT_OUTLIER"),
        ("ACTIMIZE", "ACTIMIZE::MEMO_RISK_LANGUAGE", "SCAM_LANGUAGE"),
        ("FEATURESPACE", "FEATURESPACE::BEHAV_DEV_TIME", "OFF_HOURS"),
        ("FEATURESPACE", "FEATURESPACE::BEHAV_DEV_AMOUNT_MINOR", "AMOUNT_OUTLIER"),
        ("VISA_AA", "VISA_AA::NEW_ENTITY", "NEW_PAYEE"),
        ("MC_DI", "MC_DI::DEVICE_MISMATCH", "NEW_DEVICE"),
        ("DEVICE_INTEL", "DEVICE_INTEL::NEW_DEVICE_OFF_HOURS", "OFF_HOURS"),
    ],
)
def test_vendor_reason_mapping_extended_codes(vendor, reason, expected):
    engine = DecisionEngine()
    vendor_scores = [
        VendorScore(
            vendor=vendor,
            score=0.6,
            reasons=[reason],
            latency_ms=25.0,
        )
    ]
    cop_result = CopResult(result="MATCH", registered_name=None, confidence=1.0, reason=None)
    features = {
        "has_scam_language": False,
        "amount_multiplier": 1.0,
        "scam_keywords": [],
    }

    decision = engine.aggregate_decision(vendor_scores, cop_result, features)

    assert expected in decision.canonical_reasons, f"Expected {expected} for reason {reason}"


def test_canonical_reason_order_preserved():
    engine = DecisionEngine()
    vendor_scores = [
        VendorScore(
            vendor="FICO_FALCON",
            score=0.7,
            reasons=[
                "FICO_FALCON::FIRST_PAYMENT",
                "FICO_FALCON::AMT_DEVIATION",
                "FICO_FALCON::AMT_ELEVATED",
            ],
            latency_ms=30.0,
        )
    ]
    cop_result = CopResult(result="MATCH", registered_name=None, confidence=1.0, reason=None)
    features = {
        "has_scam_language": False,
        "amount_multiplier": 1.0,
        "scam_keywords": [],
    }

    decision = engine.aggregate_decision(vendor_scores, cop_result, features)

    assert decision.canonical_reasons == ["NEW_PAYEE", "AMOUNT_OUTLIER"]
