"""
Feature Derivation Module
Calculates derived features for risk assessment:
- Amount z-scores (user's historical patterns)
- Beneficiary age (days since first payment)
- Device fingerprint tracking
- Off-hours detection
- Memo keyword scanning
"""

from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import re
import sys
import os
import uuid

# Add shared to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../shared')))

from constants import SCAM_KEYWORDS


class FeatureDerivation:
    """Derives features from payment context and historical data"""

    def __init__(self, db: Session):
        self.db = db

    def derive_features(
        self,
        user_id: str,
        beneficiary_id: Optional[str],
        beneficiary_acct_ref: Optional[str],
        amount: Decimal,
        memo: Optional[str],
        device_fingerprint: Optional[str] = None,
        timestamp: Optional[datetime] = None,
        known_beneficiary: bool = False
    ) -> Dict[str, Any]:
        """
        Derive all features for a payment request

        Returns:
            Dict with features:
            - amount_z_score: float
            - amount_mean: Decimal
            - amount_std: Decimal
            - beneficiary_age_days: int
            - beneficiary_payment_count: int
            - device_seen_before: bool
            - off_hours: bool
            - hour_of_day: int
            - scam_keywords: List[str]
            - has_scam_language: bool
        """
        timestamp = timestamp or datetime.now()

        # Calculate amount statistics
        amount_stats = self._calculate_amount_stats(user_id)
        amount_z_score = self._calculate_z_score(
            amount,
            amount_stats["mean"],
            amount_stats["std"]
        )

        # Beneficiary age and history
        beneficiary_stats = self._calculate_beneficiary_stats(user_id, beneficiary_id, beneficiary_acct_ref)

        # Device tracking
        device_seen = self._check_device_seen(user_id) if device_fingerprint else True

        # Time-based features
        off_hours = self._check_off_hours(timestamp)
        hour = timestamp.hour

        # Memo analysis
        scam_keywords_found = self._scan_memo_for_keywords(memo) if memo else []
        has_scam_language = len(scam_keywords_found) > 0

        is_known_beneficiary = beneficiary_stats["is_known"] or known_beneficiary

        return {
            "amount_z_score": amount_z_score,
            "amount_mean": float(amount_stats["mean"]),
            "amount_std": float(amount_stats["std"]),
            "amount_multiplier": float(amount / amount_stats["mean"]) if amount_stats["mean"] > 0 else 0.0,
            "beneficiary_age_days": beneficiary_stats["age_days"],
            "beneficiary_payment_count": beneficiary_stats["payment_count"],
            "is_new_beneficiary": not is_known_beneficiary,
            "is_known_beneficiary": is_known_beneficiary,
            "device_fingerprint": device_fingerprint,
            "device_seen_before": device_seen,
            "off_hours": off_hours,
            "hour_of_day": hour,
            "scam_keywords": scam_keywords_found,
            "has_scam_language": has_scam_language,
            "is_known_beneficiary": known_beneficiary,
            "timestamp": timestamp.isoformat()
        }

    def _calculate_amount_stats(self, user_id: str) -> Dict[str, Any]:
        """Calculate mean and std dev of user's historical payment amounts"""
        from app.models.payment import Payment

        user_uuid = self._parse_uuid(user_id)
        if not user_uuid:
            return {"mean": Decimal("100.00"), "std": Decimal("50.00"), "count": 0}

        result = self.db.query(
            func.avg(Payment.amount).label('mean'),
            func.stddev(Payment.amount).label('std'),
            func.count(Payment.id).label('count')
        ).filter(
            Payment.user_id == user_uuid,
            Payment.status == 'EXECUTED'
        ).first()

        if not result or result.count == 0 or result.mean is None:
            # No history, use defaults
            return {"mean": Decimal("100.00"), "std": Decimal("50.00"), "count": 0}

        mean = result.mean or Decimal("100.00")
        std = result.std or Decimal("50.00")

        # Ensure std is not zero
        if std == 0:
            std = mean * Decimal("0.1")  # 10% of mean as fallback

        return {
            "mean": mean,
            "std": std,
            "count": result.count
        }

    def _calculate_z_score(self, amount: Decimal, mean: Decimal, std: Decimal) -> float:
        """Calculate z-score for amount"""
        if std == 0:
            return 0.0
        return float((amount - mean) / std)

    def _calculate_beneficiary_stats(
        self,
        user_id: str,
        beneficiary_id: Optional[str],
        beneficiary_acct_ref: Optional[str]
    ) -> Dict[str, Any]:
        """Calculate beneficiary age and payment history"""
        from app.models.beneficiary import Beneficiary
        from app.models.payment import Payment

        user_uuid = self._parse_uuid(user_id)
        if not user_uuid:
            return {"age_days": 0, "payment_count": 0}

        beneficiary_uuid = self._parse_uuid(beneficiary_id)
        beneficiary = None

        if beneficiary_uuid:
            beneficiary = self.db.query(Beneficiary).filter(
                Beneficiary.id == beneficiary_uuid,
                Beneficiary.user_id == user_uuid
            ).first()

        if not beneficiary and beneficiary_acct_ref:
            beneficiary = self.db.query(Beneficiary).filter(
                Beneficiary.user_id == user_uuid,
                func.lower(Beneficiary.acct_ref) == beneficiary_acct_ref.lower()
            ).first()
            if beneficiary:
                beneficiary_uuid = beneficiary.id

        if not beneficiary:
            return {"age_days": 0, "payment_count": 0, "is_known": False}

        created_at = beneficiary.created_at
        if created_at is None:
            age_days = 0
        else:
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            now = datetime.now(timezone.utc)
            age_days = max((now - created_at).days, 0)

        # Count previous payments to this beneficiary
        payment_count = self.db.query(func.count(Payment.id)).filter(
            Payment.user_id == user_uuid,
            Payment.beneficiary_id == beneficiary_uuid,
            Payment.status == 'EXECUTED'
        ).scalar() or 0

        is_known = payment_count > 0 or age_days >= 30

        return {
            "age_days": age_days,
            "payment_count": payment_count,
            "is_known": is_known
        }

    def _check_device_seen(self, user_id: str) -> bool:
        """Check if device fingerprint has been seen before for this user"""
        from app.models.payment import Payment

        user_uuid = self._parse_uuid(user_id)
        if not user_uuid:
            return False

        # Check if any previous payments used this device
        count = self.db.query(func.count(Payment.id)).filter(
            Payment.user_id == user_uuid,
            Payment.status == 'EXECUTED'
        ).scalar() or 0

        # For MVP, we'll simulate this by checking if user has history
        # In production, you'd store device fingerprints separately
        # For now: if user has >5 payments, assume device is "known"
        return count > 5

    def _check_off_hours(self, timestamp: datetime) -> bool:
        """
        Check if payment is during off-hours
        Off-hours: before 7 AM or after 10 PM
        """
        hour = timestamp.hour
        return hour < 7 or hour >= 22

    def _scan_memo_for_keywords(self, memo: str) -> list:
        """Scan memo for scam-related keywords"""
        if not memo:
            return []

        memo_lower = memo.lower()
        found_keywords = []

        for keyword in SCAM_KEYWORDS:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
            if re.search(pattern, memo_lower):
                found_keywords.append(keyword)

        return found_keywords

    def _parse_uuid(self, value: Optional[str]) -> Optional[uuid.UUID]:
        """Safely parse a UUID string"""
        if not value:
            return None
        if isinstance(value, uuid.UUID):
            return value
        try:
            return uuid.UUID(str(value))
        except (ValueError, TypeError):
            return None
