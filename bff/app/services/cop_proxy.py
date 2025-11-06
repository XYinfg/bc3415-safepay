"""
Confirmation of Payee (CoP) Proxy
Mock CoP service with fuzzy name matching

In production, this would call Pay.UK CoP API or equivalent.
For MVP, we use a local registry with fuzzy matching.
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass
from sqlalchemy.orm import Session
from sqlalchemy import text
import re
import sys
import os

# Add shared to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../shared')))

from constants import COP_MATCH, COP_CLOSE_MATCH, COP_NO_MATCH, COP_NA


@dataclass
class CopResult:
    """CoP check result"""
    result: str  # MATCH, CLOSE_MATCH, NO_MATCH, N/A
    registered_name: Optional[str] = None
    confidence: float = 0.0
    reason: Optional[str] = None


class CopProxy:
    """Mock Confirmation of Payee service"""

    def __init__(self, db: Session):
        self.db = db

    def check_name(self, account_ref: str, provided_name: str) -> CopResult:
        """
        Check if provided name matches registered name for account

        Args:
            account_ref: Account reference/sort code
            provided_name: Name provided by payer

        Returns:
            CopResult with match status
        """
        if not account_ref or not provided_name:
            return CopResult(
                result=COP_NA,
                reason="Missing account reference or name"
            )

        # Look up account in CoP registry
        registered_name = self._lookup_registry(account_ref)

        if not registered_name:
            return CopResult(
                result=COP_NA,
                registered_name=None,
                reason="Account not found in registry"
            )

        # Normalize names
        provided_normalized = self._normalize_name(provided_name)
        registered_normalized = self._normalize_name(registered_name)

        # Exact match
        if provided_normalized == registered_normalized:
            return CopResult(
                result=COP_MATCH,
                registered_name=registered_name,
                confidence=1.0,
                reason="Exact match"
            )

        # Fuzzy match using Jaro-Winkler
        similarity = self._jaro_winkler_similarity(provided_normalized, registered_normalized)

        if similarity >= 0.90:
            return CopResult(
                result=COP_CLOSE_MATCH,
                registered_name=registered_name,
                confidence=similarity,
                reason=f"Close match ({similarity:.2f} similarity)"
            )
        else:
            return CopResult(
                result=COP_NO_MATCH,
                registered_name=registered_name,
                confidence=similarity,
                reason=f"No match ({similarity:.2f} similarity)"
            )

    def _lookup_registry(self, account_ref: str) -> Optional[str]:
        """Look up account in CoP registry"""
        result = self.db.execute(
            text("SELECT registered_name FROM cop_registry WHERE acct_ref = :acct_ref"),
            {"acct_ref": account_ref}
        ).fetchone()

        return result[0] if result else None

    def _normalize_name(self, name: str) -> str:
        """
        Normalize name for comparison
        - Lowercase
        - Remove punctuation
        - Remove extra whitespace
        - Remove common company suffixes
        """
        # Lowercase
        name = name.lower()

        # Remove common suffixes
        suffixes = [
            'ltd', 'limited', 'llc', 'inc', 'incorporated',
            'pte', 'pty', 'plc', 'corp', 'corporation',
            'co', 'company'
        ]
        for suffix in suffixes:
            # Remove with word boundaries
            name = re.sub(r'\b' + suffix + r'\b', '', name)

        # Remove punctuation (keep spaces)
        name = re.sub(r'[^\w\s]', '', name)

        # Normalize whitespace
        name = ' '.join(name.split())

        return name.strip()

    def _jaro_winkler_similarity(self, s1: str, s2: str) -> float:
        """
        Calculate Jaro-Winkler similarity between two strings
        Returns value between 0.0 and 1.0

        Simplified implementation for MVP
        """
        if s1 == s2:
            return 1.0

        if not s1 or not s2:
            return 0.0

        # Calculate Jaro similarity
        jaro = self._jaro_similarity(s1, s2)

        # Jaro-Winkler adds weight to common prefix
        prefix_length = 0
        for i in range(min(len(s1), len(s2), 4)):  # Max prefix length of 4
            if s1[i] == s2[i]:
                prefix_length += 1
            else:
                break

        p = 0.1  # Scaling factor (standard value)
        jaro_winkler = jaro + (prefix_length * p * (1 - jaro))

        return round(jaro_winkler, 3)

    def _jaro_similarity(self, s1: str, s2: str) -> float:
        """
        Calculate Jaro similarity
        """
        if s1 == s2:
            return 1.0

        len1 = len(s1)
        len2 = len(s2)

        if len1 == 0 or len2 == 0:
            return 0.0

        # Maximum allowed distance
        match_distance = max(len1, len2) // 2 - 1
        match_distance = max(0, match_distance)

        # Initialize arrays
        s1_matches = [False] * len1
        s2_matches = [False] * len2

        matches = 0
        transpositions = 0

        # Identify matches
        for i in range(len1):
            start = max(0, i - match_distance)
            end = min(i + match_distance + 1, len2)

            for j in range(start, end):
                if s2_matches[j] or s1[i] != s2[j]:
                    continue
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break

        if matches == 0:
            return 0.0

        # Count transpositions
        k = 0
        for i in range(len1):
            if not s1_matches[i]:
                continue
            while not s2_matches[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1

        jaro = (
            matches / len1 +
            matches / len2 +
            (matches - transpositions / 2) / matches
        ) / 3.0

        return round(jaro, 3)
