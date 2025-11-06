"""
Test script for Decision Orchestrator
Verifies the complete risk assessment flow
"""

import asyncio
import sys
import os
from decimal import Decimal
from datetime import datetime
from sqlalchemy import text

# Add app to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.core.database import SessionLocal
from app.services.decision_orchestrator import DecisionOrchestrator


async def test_scenario(
    orchestrator: DecisionOrchestrator,
    scenario_name: str,
    **payment_details
):
    """Test a payment scenario"""
    print(f"\n{'=' * 60}")
    print(f"Scenario: {scenario_name}")
    print(f"{'=' * 60}")

    # Run assessment
    result = await orchestrator.assess_payment(**payment_details)

    # Format for display
    formatted = orchestrator.format_for_api(result)

    print(f"\nRisk Score: {formatted['score']:.3f}")
    print(f"Tier: {formatted['tier']}")
    print(f"CoP Result: {formatted['cop_result']}")
    print(f"Canonical Reasons: {', '.join(formatted['canonical_reasons'])}")
    print(f"Explanation: {formatted['explanation']}")
    print(f"Latency: {formatted['latency_ms']:.2f}ms")

    if formatted['intervention']:
        intervention = formatted['intervention']
        print(f"\n🚨 INTERVENTION TRIGGERED")
        print(f"Policy Version: {intervention['policy_version']}")
        print(f"Title: {intervention['message']['title']}")
        print(f"Body: {intervention['message']['body']}")
        print(f"Chips: {', '.join(intervention['message']['chips'])}")
        print(f"CTAs: {', '.join(intervention['ctas'])}")
    else:
        print(f"\n✅ No intervention needed")

    return result


async def main():
    """Run test scenarios"""
    print("=" * 60)
    print("Decision Orchestrator Test Suite")
    print("=" * 60)

    # Create database session
    db = SessionLocal()

    try:
        # Initialize orchestrator
        orchestrator = DecisionOrchestrator(db)

        # Get a demo user ID from database
        result = db.execute(text("SELECT id FROM users LIMIT 1")).fetchone()
        if not result:
            print("❌ No users found in database. Please run seed script first.")
            return

        user_id = str(result[0])

        # Get a known beneficiary
        result = db.execute(
            text("SELECT id, name, acct_ref FROM beneficiaries WHERE user_id = :user_id LIMIT 1"),
            {"user_id": user_id}
        ).fetchone()

        if not result:
            print("❌ No beneficiaries found. Please run seed script first.")
            return

        known_ben_id, known_ben_name, known_ben_acct = result

        # Scenario 1: Normal payment to known beneficiary
        await test_scenario(
            orchestrator,
            "Normal Payment (LOW risk)",
            user_id=user_id,
            beneficiary_id=str(known_ben_id),
            beneficiary_name=known_ben_name,
            beneficiary_acct_ref=known_ben_acct,
            amount=Decimal("150.00"),
            currency="SGD",
            memo="Regular payment",
            known_beneficiary=True
        )

        # Scenario 2: Large amount to known beneficiary (MEDIUM risk)
        await test_scenario(
            orchestrator,
            "Large Amount to Known Beneficiary (MEDIUM risk)",
            user_id=user_id,
            beneficiary_id=str(known_ben_id),
            beneficiary_name=known_ben_name,
            beneficiary_acct_ref=known_ben_acct,
            amount=Decimal("1500.00"),
            currency="SGD",
            memo="Large payment",
            known_beneficiary=True
        )

        # Scenario 3: New beneficiary with CoP mismatch (HIGH risk)
        await test_scenario(
            orchestrator,
            "New Beneficiary + CoP No Match (HIGH risk)",
            user_id=user_id,
            beneficiary_id=None,
            beneficiary_name="Suspicious Investment Ltd",
            beneficiary_acct_ref="SUS999",
            amount=Decimal("4500.00"),
            currency="SGD",
            memo="urgent investment opportunity",
            device_fingerprint="new_device_123",
            known_beneficiary=False
        )

        # Scenario 4: New beneficiary with scam language (HIGH risk)
        await test_scenario(
            orchestrator,
            "New Beneficiary + Scam Language (HIGH risk)",
            user_id=user_id,
            beneficiary_id=None,
            beneficiary_name="John Smith",
            beneficiary_acct_ref="JSMITH1",
            amount=Decimal("2000.00"),
            currency="SGD",
            memo="urgent refund required",
            device_fingerprint="device_456",
            known_beneficiary=False
        )

        # Scenario 5: Off-hours payment with high amount (HIGH risk)
        off_hours_time = datetime.now().replace(hour=3, minute=0)  # 3 AM
        await test_scenario(
            orchestrator,
            "Off-Hours + High Amount (MEDIUM-HIGH risk)",
            user_id=user_id,
            beneficiary_id=str(known_ben_id),
            beneficiary_name=known_ben_name,
            beneficiary_acct_ref=known_ben_acct,
            amount=Decimal("3000.00"),
            currency="SGD",
            memo="late night payment",
            timestamp=off_hours_time,
            known_beneficiary=True
        )

        print(f"\n{'=' * 60}")
        print("✅ All test scenarios completed successfully!")
        print(f"{'=' * 60}\n")

    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(main())
