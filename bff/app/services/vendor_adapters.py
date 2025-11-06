"""
Vendor Adapter Mocks
Simulates responses from fraud detection vendors:
- FICO Falcon
- NICE Actimize
- Featurespace ARIC
- Visa Advanced Authorization
- Mastercard Decision Intelligence
- Device Intelligence
"""

from typing import Dict, Any, List
from dataclasses import dataclass
import asyncio


@dataclass
class VendorScore:
    """Standard vendor score response"""
    vendor: str
    score: float  # 0.0 to 1.0
    reasons: List[str]  # Vendor-specific reason codes
    latency_ms: float = 0.0


class VendorAdapters:
    """Mock vendor adapters for fraud detection"""

    @staticmethod
    async def falcon_score(features: Dict[str, Any]) -> VendorScore:
        """
        FICO Falcon adapter
        Focuses on: new accounts, amount deviations
        """
        await asyncio.sleep(0.05)  # Simulate 50ms latency

        is_known = features.get("is_known_beneficiary", False)
        score = 0.08 if is_known else 0.15
        reasons = []

        # Check for new beneficiary
        if not is_known and features.get("is_new_beneficiary"):
            score += 0.35
            reasons.append("FICO_FALCON::NEW_ACCOUNT")

        # Check amount z-score
        amount_z = features.get("amount_z_score", 0)
        if amount_z > 2.0:
            score += 0.15 if is_known else 0.25
            reasons.append("FICO_FALCON::AMT_DEVIATION")
        elif amount_z > 1.5:
            score += 0.08 if is_known else 0.15
            reasons.append("FICO_FALCON::AMT_ELEVATED")

        # Check beneficiary payment history
        if not is_known and features.get("beneficiary_payment_count", 0) == 0:
            score += 0.10
            reasons.append("FICO_FALCON::FIRST_PAYMENT")

        return VendorScore(
            vendor="FICO_FALCON",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=50.0
        )

    @staticmethod
    async def actimize_score(features: Dict[str, Any]) -> VendorScore:
        """
        NICE Actimize adapter
        Focuses on: behavioral patterns, entity risk
        """
        await asyncio.sleep(0.08)  # Simulate 80ms latency

        is_known = features.get("is_known_beneficiary", False)
        score = 0.06 if is_known else 0.10
        reasons = []

        # Very new beneficiary (< 1 day)
        if not is_known and features.get("beneficiary_age_days", 999) < 1:
            score += 0.40
            reasons.append("ACTIMIZE::BENEFICIARY_AGE_LT_1D")

        # Large amount multiplier
        multiplier = features.get("amount_multiplier", 1.0)
        if multiplier > 5.0:
            score += 0.42 if is_known else 0.50
            reasons.append("ACTIMIZE::AMOUNT_EXTREME")
        elif multiplier > 3.0:
            score += 0.25 if is_known else 0.30
            reasons.append("ACTIMIZE::AMOUNT_OUTLIER_3X")
        elif multiplier > 2.0:
            score += 0.12 if is_known else 0.20
            reasons.append("ACTIMIZE::AMOUNT_OUTLIER_2X")

        # Scam language in memo
        if features.get("has_scam_language"):
            score += 0.25
            reasons.append("ACTIMIZE::MEMO_RISK_LANGUAGE")

        return VendorScore(
            vendor="ACTIMIZE",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=80.0
        )

    @staticmethod
    async def featurespace_score(features: Dict[str, Any]) -> VendorScore:
        """
        Featurespace ARIC adapter
        Focuses on: behavioral deviations, ML-based anomaly detection
        """
        await asyncio.sleep(0.06)  # Simulate 60ms latency

        is_known = features.get("is_known_beneficiary", False)
        score = 0.07 if is_known else 0.12
        reasons = []

        # New device
        if not features.get("device_seen_before", True):
            score += 0.20
            reasons.append("FEATURESPACE::BEHAV_DEV_NEW_DEVICE")

        # Amount deviation
        amount_z = features.get("amount_z_score", 0)
        if amount_z > 2.5:
            score += 0.18 if is_known else 0.30
            reasons.append("FEATURESPACE::BEHAV_DEV_AMOUNT")
        elif amount_z > 1.8:
            score += 0.10 if is_known else 0.15
            reasons.append("FEATURESPACE::BEHAV_DEV_AMOUNT_MINOR")

        # Off-hours payment
        if features.get("off_hours"):
            score += 0.15
            reasons.append("FEATURESPACE::BEHAV_DEV_TIME")

        # Combination: new beneficiary + high amount
        if features.get("is_new_beneficiary") and amount_z > 1.5:
            score += 0.20
            reasons.append("FEATURESPACE::BEHAV_DEV_COMBINED")

        return VendorScore(
            vendor="FEATURESPACE",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=60.0
        )

    @staticmethod
    async def visa_aa_score(features: Dict[str, Any]) -> VendorScore:
        """
        Visa Advanced Authorization adapter
        Focuses on: entity risk, network-level signals
        """
        await asyncio.sleep(0.07)  # Simulate 70ms latency

        score = 0.08
        reasons = []

        # High-risk amount patterns
        multiplier = features.get("amount_multiplier", 1.0)
        if multiplier > 4.0:
            score += 0.35
            reasons.append("VISA_AA::ENTITY_RISK_HIGH")
        elif multiplier > 2.5:
            score += 0.20
            reasons.append("VISA_AA::ENTITY_RISK_MEDIUM")

        # First-time payee
        if features.get("beneficiary_payment_count", 0) == 0:
            score += 0.15
            reasons.append("VISA_AA::NEW_ENTITY")

        return VendorScore(
            vendor="VISA_AA",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=70.0
        )

    @staticmethod
    async def mastercard_di_score(features: Dict[str, Any]) -> VendorScore:
        """
        Mastercard Decision Intelligence adapter
        Focuses on: location, device, time-based patterns
        """
        await asyncio.sleep(0.06)  # Simulate 60ms latency

        score = 0.05
        reasons = []

        # Off-hours
        if features.get("off_hours"):
            score += 0.20
            reasons.append("MC_DI::TIME_MISMATCH")

        # New device
        if not features.get("device_seen_before", True):
            score += 0.25
            reasons.append("MC_DI::DEVICE_MISMATCH")

        # Suspicious hour (very late night: 2-5 AM)
        hour = features.get("hour_of_day", 12)
        if 2 <= hour < 5:
            score += 0.15
            reasons.append("MC_DI::SUSPICIOUS_HOUR")

        return VendorScore(
            vendor="MC_DI",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=60.0
        )

    @staticmethod
    async def device_intel_score(features: Dict[str, Any]) -> VendorScore:
        """
        Device Intelligence adapter
        Focuses on: device fingerprinting, behavioral biometrics
        """
        await asyncio.sleep(0.04)  # Simulate 40ms latency

        score = 0.03
        reasons = []

        # Unseen device
        if not features.get("device_seen_before", True):
            score += 0.25
            reasons.append("DEVICE_INTEL::NEW_DEVICE")

        # Off-hours on new device (higher risk)
        if not features.get("device_seen_before", True) and features.get("off_hours"):
            score += 0.20
            reasons.append("DEVICE_INTEL::NEW_DEVICE_OFF_HOURS")

        return VendorScore(
            vendor="DEVICE_INTEL",
            score=min(score, 0.98),
            reasons=reasons,
            latency_ms=40.0
        )

    @staticmethod
    async def get_all_scores(features: Dict[str, Any]) -> List[VendorScore]:
        """
        Call all vendor adapters in parallel
        Returns list of VendorScore objects
        """
        tasks = [
            VendorAdapters.falcon_score(features),
            VendorAdapters.actimize_score(features),
            VendorAdapters.featurespace_score(features),
            VendorAdapters.visa_aa_score(features),
            VendorAdapters.mastercard_di_score(features),
            VendorAdapters.device_intel_score(features),
        ]

        scores = await asyncio.gather(*tasks)
        return list(scores)
