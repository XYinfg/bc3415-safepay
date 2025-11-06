"""
Decision Aggregation Engine
Combines vendor scores, CoP results, and features into a unified risk decision
"""

from typing import Dict, Any, List
from dataclasses import dataclass
import sys
import os

# Add shared to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../shared')))

from constants import (
    VENDOR_REASON_MAPPING,
    RISK_TIER_HIGH, RISK_TIER_MEDIUM, RISK_TIER_LOW,
    COP_NO_MATCH, COP_CLOSE_MATCH, COP_MATCH,
    DEFAULT_THRESHOLD_HIGH, DEFAULT_THRESHOLD_MEDIUM
)

from app.services.vendor_adapters import VendorScore
from app.services.cop_proxy import CopResult


@dataclass
class RiskDecision:
    """Unified risk assessment decision"""
    score: float  # 0.0 to 1.0
    tier: str  # HIGH, MEDIUM, LOW
    canonical_reasons: List[str]
    vendor_sources: List[Dict[str, Any]]
    cop_result: str
    cop_registered_name: str = None
    features: Dict[str, Any] = None
    explanation: str = ""


class DecisionEngine:
    """Aggregates vendor scores and CoP results into risk decision"""

    def __init__(self, threshold_high: float = None, threshold_medium: float = None):
        self.threshold_high = threshold_high or DEFAULT_THRESHOLD_HIGH
        self.threshold_medium = threshold_medium or DEFAULT_THRESHOLD_MEDIUM

    def aggregate_decision(
        self,
        vendor_scores: List[VendorScore],
        cop_result: CopResult,
        features: Dict[str, Any]
    ) -> RiskDecision:
        """
        Aggregate all signals into a unified risk decision

        Args:
            vendor_scores: List of scores from vendor adapters
            cop_result: Result from CoP check
            features: Derived features

        Returns:
            RiskDecision with aggregated score and canonical reasons
        """
        # Calculate aggregated score (using max for MVP - simple and conservative)
        vendor_score = max([vs.score for vs in vendor_scores]) if vendor_scores else 0.0

        # Boost score if CoP fails
        cop_boost = 0.0
        if cop_result.result == COP_NO_MATCH:
            cop_boost = 0.20
        elif cop_result.result == COP_CLOSE_MATCH:
            cop_boost = 0.10

        final_score = min(vendor_score + cop_boost, 0.99)

        # Map vendor reasons to canonical reasons
        canonical_reasons = self._map_to_canonical_reasons(vendor_scores)

        # Add CoP reason if applicable
        if cop_result.result == COP_NO_MATCH:
            canonical_reasons.append("COP_NO_MATCH")
        elif cop_result.result == COP_CLOSE_MATCH:
            canonical_reasons.append("COP_CLOSE_MATCH")

        # Add memo reason if scam language detected
        if features.get("has_scam_language"):
            if "SCAM_LANGUAGE" not in canonical_reasons:
                canonical_reasons.append("SCAM_LANGUAGE")

        # Ensure behavioural reasons are reflected when vendors do not emit them
        if features.get("is_new_beneficiary") and "NEW_PAYEE" not in canonical_reasons:
            canonical_reasons.append("NEW_PAYEE")
        if features.get("off_hours") and "OFF_HOURS" not in canonical_reasons:
            canonical_reasons.append("OFF_HOURS")

        # Deduplicate reasons while preserving order
        canonical_reasons = list(dict.fromkeys(canonical_reasons))

        # Escalate score for dangerous combinations
        if (
            "COP_NO_MATCH" in canonical_reasons
            and "SCAM_LANGUAGE" in canonical_reasons
            and not features.get("is_known_beneficiary", False)
        ):
            final_score = max(final_score, 0.9)
        elif (
            "COP_NO_MATCH" in canonical_reasons
            and "NEW_PAYEE" in canonical_reasons
            and not features.get("is_known_beneficiary", False)
        ):
            final_score = max(final_score, 0.86)
        elif features.get("has_scam_language") and not features.get("is_known_beneficiary", False):
            final_score = max(final_score, 0.8)

        # Determine tier
        tier = self._determine_tier(final_score)

        # Generate explanation
        explanation = self._generate_explanation(
            tier, final_score, canonical_reasons, vendor_scores
        )

        # Prepare vendor sources for audit trail
        vendor_sources = [
            {
                "vendor": vs.vendor,
                "score": vs.score,
                "reasons": vs.reasons,
                "latency_ms": vs.latency_ms
            }
            for vs in vendor_scores
        ]

        return RiskDecision(
            score=round(final_score, 3),
            tier=tier,
            canonical_reasons=canonical_reasons,
            vendor_sources=vendor_sources,
            cop_result=cop_result.result,
            cop_registered_name=cop_result.registered_name,
            features=features,
            explanation=explanation
        )

    def _map_to_canonical_reasons(self, vendor_scores: List[VendorScore]) -> List[str]:
        """Map vendor-specific reasons to canonical taxonomy"""
        canonical = []

        for vs in vendor_scores:
            for reason in vs.reasons:
                # Look up canonical mapping
                canonical_reason = VENDOR_REASON_MAPPING.get(reason)
                if canonical_reason and canonical_reason not in canonical:
                    canonical.append(canonical_reason)

        return canonical

    def _determine_tier(self, score: float) -> str:
        """Determine risk tier from score"""
        if score >= self.threshold_high:
            return RISK_TIER_HIGH
        elif score >= self.threshold_medium:
            return RISK_TIER_MEDIUM
        else:
            return RISK_TIER_LOW

    def _generate_explanation(
        self,
        tier: str,
        score: float,
        canonical_reasons: List[str],
        vendor_scores: List[VendorScore]
    ) -> str:
        """Generate human-readable explanation"""
        if tier == RISK_TIER_LOW:
            return f"Payment appears normal (risk score: {score:.2f})"

        parts = [f"Payment flagged as {tier} risk (score: {score:.2f})."]

        if canonical_reasons:
            reason_str = ", ".join(canonical_reasons)
            parts.append(f"Reasons: {reason_str}.")

        # Mention which vendors flagged
        flagging_vendors = [vs.vendor for vs in vendor_scores if vs.score > 0.3]
        if flagging_vendors:
            vendor_str = ", ".join(flagging_vendors)
            parts.append(f"Flagged by: {vendor_str}.")

        return " ".join(parts)
