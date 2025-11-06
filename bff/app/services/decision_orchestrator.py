"""
Decision Orchestrator
Main service that coordinates:
- Feature derivation
- Vendor adapter calls
- CoP checking
- Decision aggregation
- Intervention determination
"""

from typing import Dict, Any, Optional
from decimal import Decimal
from datetime import datetime
from sqlalchemy.orm import Session
import os

from app.services.features import FeatureDerivation
from app.services.vendor_adapters import VendorAdapters
from app.services.cop_proxy import CopProxy, CopResult
from app.services.decision_engine import DecisionEngine, RiskDecision
from app.services.intervention_engine import InterventionEngine, Intervention


class DecisionOrchestrator:
    """
    Orchestrates the complete risk assessment flow
    """

    def __init__(
        self,
        db: Session,
        policy_file: str = None
    ):
        self.db = db
        self.feature_derivation = FeatureDerivation(db)
        self.cop_proxy = CopProxy(db)
        self.decision_engine = DecisionEngine()

        # Load policy configuration
        if not policy_file:
            policy_file = os.path.join(
                os.path.dirname(__file__),
                "../../../config/policy.yaml"
            )
        self.intervention_engine = InterventionEngine(policy_file)

    async def assess_payment(
        self,
        user_id: str,
        beneficiary_id: Optional[str],
        beneficiary_name: str,
        beneficiary_acct_ref: str,
        amount: Decimal,
        currency: str,
        memo: Optional[str] = None,
        device_fingerprint: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        known_beneficiary: bool = False
    ) -> Dict[str, Any]:
        """
        Perform complete risk assessment for a payment

        Returns:
            Dict with:
            - risk_decision: RiskDecision object
            - intervention: Intervention object (if warranted)
            - features: Derived features
            - timing: Performance metrics
        """
        timestamp = timestamp or datetime.now()
        start_time = timestamp

        # Step 1: Derive features
        features = self.feature_derivation.derive_features(
            user_id=user_id,
            beneficiary_id=beneficiary_id,
            beneficiary_acct_ref=beneficiary_acct_ref,
            amount=amount,
            memo=memo,
            device_fingerprint=device_fingerprint,
            timestamp=timestamp,
            known_beneficiary=known_beneficiary
        )

        # Step 2: Call vendor adapters in parallel
        vendor_scores = await VendorAdapters.get_all_scores(features)

        # Step 3: Check CoP
        cop_result = self.cop_proxy.check_name(beneficiary_acct_ref, beneficiary_name)
        if known_beneficiary and cop_result.result in {"NO_MATCH", "CLOSE_MATCH"}:
            cop_result = CopResult(
                result="MATCH",
                registered_name=cop_result.registered_name,
                confidence=max(cop_result.confidence, 0.85),
                reason="Known beneficiary override based on saved payee"
            )

        # Step 4: Aggregate decision
        risk_decision = self.decision_engine.aggregate_decision(
            vendor_scores=vendor_scores,
            cop_result=cop_result,
            features=features
        )

        # Step 5: Determine intervention
        intervention = self.intervention_engine.determine_intervention(risk_decision)

        # Calculate timing
        end_time = datetime.now()
        total_latency_ms = (end_time - start_time).total_seconds() * 1000

        return {
            "risk_decision": risk_decision,
            "intervention": intervention,
            "features": features,
            "timing": {
                "total_latency_ms": round(total_latency_ms, 2),
                "vendor_latencies": {vs.vendor: vs.latency_ms for vs in vendor_scores}
            }
        }

    def format_for_api(self, assessment: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format assessment result for API response

        Returns:
            Dict suitable for JSON serialization
        """
        risk_decision: RiskDecision = assessment["risk_decision"]
        intervention: Optional[Intervention] = assessment["intervention"]

        # Base response
        result = {
            "score": risk_decision.score,
            "tier": risk_decision.tier,
            "canonical_reasons": risk_decision.canonical_reasons,
            "cop_result": risk_decision.cop_result,
            "explanation": risk_decision.explanation,
            "vendor_sources": risk_decision.vendor_sources,
            "features": risk_decision.features,
            "policy_version": self.intervention_engine.policy_version
        }

        # Add intervention if present
        if intervention:
            result["intervention"] = {
                "message": {
                    "title": intervention.message.title,
                    "body": intervention.message.body,
                    "chips": intervention.message.chips
                },
                "ctas": intervention.ctas,
                "policy_version": intervention.policy_version
            }
        else:
            result["intervention"] = None

        # Add timing info
        result["latency_ms"] = assessment["timing"]["total_latency_ms"]

        return result
