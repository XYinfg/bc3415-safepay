"""
Intervention Engine
Applies policy-as-config rules to determine warning messages and CTAs

Reads policy.yaml and matches risk decisions to intervention strategies
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import yaml
import os
import sys

# Add shared to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../shared')))

from constants import CANONICAL_REASONS

from app.services.decision_engine import RiskDecision


@dataclass
class InterventionMessage:
    """Warning message for user"""
    title: str
    body: str
    chips: List[str]  # Reason chips to display


@dataclass
class Intervention:
    """Complete intervention with message and CTAs"""
    message: InterventionMessage
    ctas: List[str]  # Call-to-action buttons
    policy_version: str


class InterventionEngine:
    """Determines interventions based on policy configuration"""

    def __init__(self, policy_file: str):
        self.policy = self._load_policy(policy_file)
        self.policy_version = self.policy.get("version", "unknown")

    def _load_policy(self, policy_file: str) -> Dict[str, Any]:
        """Load policy configuration from YAML"""
        try:
            with open(policy_file, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            # Return default policy if file not found
            return self._default_policy()
        except Exception as e:
            print(f"Warning: Failed to load policy file: {e}")
            return self._default_policy()

    def _default_policy(self) -> Dict[str, Any]:
        """Default policy configuration"""
        return {
            "version": "default",
            "thresholds": {"high": 0.75, "medium": 0.45},
            "triggers": [
                {
                    "when": {"tier": "HIGH"},
                    "message_id": "TYP_GENERIC_STRONG",
                    "ctas": ["COOL_OFF_120S", "CALL_BACK", "PROCEED_ANYWAY"]
                }
            ],
            "messages": {
                "TYP_GENERIC_STRONG": {
                    "title": "This transfer looks risky.",
                    "body": "It's unusual for your activity and may fit known scam patterns.",
                    "chips_from_reasons": True
                }
            }
        }

    def determine_intervention(self, decision: RiskDecision) -> Optional[Intervention]:
        """
        Determine intervention based on risk decision and policy

        Args:
            decision: RiskDecision from DecisionEngine

        Returns:
            Intervention if warranted, None if no intervention needed
        """
        # Match decision against policy triggers
        for trigger in self.policy.get("triggers", []):
            if self._matches_trigger(trigger["when"], decision):
                # Found matching trigger
                message_id = trigger["message_id"]
                ctas = trigger["ctas"]

                # Build message
                message = self._build_message(message_id, decision)

                return Intervention(
                    message=message,
                    ctas=ctas,
                    policy_version=self.policy_version
                )

        # No intervention needed
        return None

    def _matches_trigger(self, condition: Dict[str, Any], decision: RiskDecision) -> bool:
        """Check if decision matches trigger condition"""
        # Check tier
        if "tier" in condition:
            if decision.tier != condition["tier"]:
                return False

        # Check if any of the specified reasons are present
        if "reasons_any" in condition:
            required_reasons = condition["reasons_any"]
            if not any(reason in decision.canonical_reasons for reason in required_reasons):
                return False

        # Check if all specified reasons are present
        if "reasons_all" in condition:
            required_reasons = condition["reasons_all"]
            if not all(reason in decision.canonical_reasons for reason in required_reasons):
                return False

        return True

    def _build_message(self, message_id: str, decision: RiskDecision) -> InterventionMessage:
        """Build warning message from message template"""
        message_config = self.policy.get("messages", {}).get(message_id, {})

        title = message_config.get("title", "Please review this payment")
        body = message_config.get("body", "This payment requires additional verification.")

        # Build chips from canonical reasons
        chips = []
        if message_config.get("chips_from_reasons", False):
            chips = self._format_reason_chips(decision)

        return InterventionMessage(
            title=title,
            body=body,
            chips=chips
        )

    def _format_reason_chips(self, decision: RiskDecision) -> List[str]:
        """Format canonical reasons as user-friendly chips"""
        chips = []

        for reason in decision.canonical_reasons:
            chip_text = self._reason_to_chip(reason, decision.features)
            if chip_text:
                chips.append(chip_text)

        return chips

    def _reason_to_chip(self, reason: str, features: Dict[str, Any]) -> str:
        """Convert canonical reason to user-friendly chip text"""
        if reason == "NEW_PAYEE":
            return "New payee"
        elif reason == "AMOUNT_OUTLIER":
            multiplier = features.get("amount_multiplier", 1.0)
            if multiplier > 1.0:
                return f"{multiplier:.1f}× usual amount"
            else:
                return "Unusual amount"
        elif reason == "COP_NO_MATCH":
            return "Name doesn't match"
        elif reason == "COP_CLOSE_MATCH":
            return "Name may not match"
        elif reason == "NEW_DEVICE":
            return "New device"
        elif reason == "OFF_HOURS":
            return "Unusual time"
        elif reason == "SCAM_LANGUAGE":
            keywords = features.get("scam_keywords", [])
            if keywords:
                return f"'{keywords[0]}' in note"
            return "Suspicious language"
        else:
            # Fallback: use canonical reason description
            return CANONICAL_REASONS.get(reason, reason)
