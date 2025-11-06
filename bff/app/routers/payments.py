"""
Payment endpoints router
Handles /payments/quote and /payments/execute
"""

from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import Optional
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from app.core.database import get_db
from app.schemas.payment import (
    PaymentQuoteRequest,
    PaymentQuoteResponse,
    PaymentExecuteRequest,
    PaymentExecuteResponse,
    RiskPayload,
    InterventionResponse,
    RiskMessage,
)
from app.services.decision_orchestrator import DecisionOrchestrator
from app.models.payment import Payment
from app.models.risk_event import RiskEvent
from app.models.audit_log import AuditLog
from app.models.beneficiary import Beneficiary

router = APIRouter()


@router.post("/quote", response_model=PaymentQuoteResponse)
async def quote_payment(
    request: PaymentQuoteRequest,
    db: Session = Depends(get_db)
):
    """
    Quote a payment and assess risk
    Returns quote_id with risk assessment and intervention if needed
    """
    try:
        # Initialize orchestrator
        orchestrator = DecisionOrchestrator(db)

        try:
            user_uuid = uuid.UUID(request.user_id)
        except (TypeError, ValueError):
            raise HTTPException(status_code=400, detail="Invalid user_id format")

        beneficiary_uuid: Optional[uuid.UUID] = None
        beneficiary_acct_ref = (request.beneficiary.acct_ref or "").strip()

        beneficiary_record = None

        if request.beneficiary.id:
            try:
                candidate_uuid = uuid.UUID(request.beneficiary.id)
                beneficiary_record = db.query(Beneficiary).filter(
                    Beneficiary.id == candidate_uuid,
                    Beneficiary.user_id == user_uuid
                ).first()
                if beneficiary_record:
                    beneficiary_uuid = beneficiary_record.id
            except (TypeError, ValueError):
                raise HTTPException(status_code=400, detail="Invalid beneficiary id format")

        if not beneficiary_uuid and beneficiary_acct_ref:
            beneficiary_record = db.query(Beneficiary).filter(
                Beneficiary.user_id == user_uuid,
                func.lower(Beneficiary.acct_ref) == beneficiary_acct_ref.lower()
            ).first()
            if beneficiary_record:
                beneficiary_uuid = beneficiary_record.id

        beneficiary_has_history = False
        if beneficiary_uuid:
            history_count = db.query(func.count(Payment.id)).filter(
                Payment.user_id == user_uuid,
                Payment.beneficiary_id == beneficiary_uuid,
                Payment.status == "EXECUTED"
            ).scalar() or 0
            beneficiary_has_history = history_count > 0
            if not beneficiary_has_history and beneficiary_record and beneficiary_record.created_at:
                created_at = beneficiary_record.created_at
                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)
                age_days = (datetime.now(timezone.utc) - created_at).days
                beneficiary_has_history = age_days >= 30

        # Create payment record with QUOTED status
        payment = Payment(
            id=uuid.uuid4(),
            user_id=user_uuid,
            beneficiary_id=beneficiary_uuid,
            amount=request.amount,
            currency=request.currency,
            memo=request.memo,
            status="QUOTED"
        )
        db.add(payment)
        db.flush()  # Get payment ID

        # Assess risk
        assessment = await orchestrator.assess_payment(
            user_id=request.user_id,
            beneficiary_id=str(beneficiary_uuid) if beneficiary_uuid else request.beneficiary.id,
            beneficiary_name=request.beneficiary.name,
            beneficiary_acct_ref=beneficiary_acct_ref,
            amount=request.amount,
            currency=request.currency,
            memo=request.memo,
            device_fingerprint=request.device.fingerprint if request.device else None,
            known_beneficiary=beneficiary_has_history
        )

        # Store risk event
        risk_decision = assessment["risk_decision"]
        policy_version = orchestrator.intervention_engine.policy_version
        if assessment["intervention"]:
            policy_version = assessment["intervention"].policy_version

        risk_event = RiskEvent(
            id=uuid.uuid4(),
            payment_id=payment.id,
            tier=risk_decision.tier,
            score=Decimal(str(risk_decision.score)),
            sources=risk_decision.vendor_sources,
            canonical_reasons=risk_decision.canonical_reasons,
            cop_result=risk_decision.cop_result,
            explanation=risk_decision.explanation,
            policy_version=policy_version,
            features=risk_decision.features
        )
        db.add(risk_event)

        # Log audit event
        audit = AuditLog(
            id=uuid.uuid4(),
            actor=f"user:{request.user_id}",
            action="REQUEST_QUOTE",
            target_id=payment.id,
            payload={
                "amount": str(request.amount),
                "beneficiary_name": request.beneficiary.name,
                "risk_tier": risk_decision.tier
            }
        )
        db.add(audit)

        # Store quote_id in payment
        payment.quote_id = risk_event.id

        db.commit()

        # Format response
        formatted = orchestrator.format_for_api(assessment)

        # Build response
        intervention_payload = None
        intervention_data = formatted.get("intervention")
        if intervention_data:
            intervention_payload = InterventionResponse(
                message=RiskMessage(
                    title=intervention_data["message"]["title"],
                    body=intervention_data["message"]["body"],
                    chips=intervention_data["message"]["chips"]
                ),
                ctas=intervention_data["ctas"],
                policy_version=intervention_data["policy_version"]
            )

        risk_payload = RiskPayload(
            tier=formatted["tier"],
            score=formatted["score"],
            canonical_reasons=formatted.get("canonical_reasons", []),
            cop_result=formatted.get("cop_result") or "N/A",
            explanation=formatted.get("explanation", ""),
            intervention=intervention_payload,
            latency_ms=formatted.get("latency_ms", 0.0),
            vendor_sources=formatted.get("vendor_sources"),
            features=formatted.get("features"),
            policy_version=formatted.get("policy_version")
        )

        return PaymentQuoteResponse(
            quote_id=str(risk_event.id),
            fees=Decimal("0.00"),
            risk=risk_payload
        )

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing quote: {str(e)}")


@router.post("/execute", response_model=PaymentExecuteResponse)
async def execute_payment(
    request: PaymentExecuteRequest,
    idempotency_key: Optional[str] = Header(None, alias="Idempotency-Key"),
    db: Session = Depends(get_db)
):
    """
    Execute a quoted payment
    Requires Idempotency-Key header for duplicate prevention
    """
    try:
        if not idempotency_key:
            raise HTTPException(status_code=400, detail="Idempotency-Key header is required")

        # Check for duplicate request
        existing = db.query(Payment).filter(
            Payment.idempotency_key == idempotency_key
        ).first()

        if existing and existing.status == "EXECUTED":
            # Return existing result
            return PaymentExecuteResponse(
                payment_id=str(existing.id),
                status=existing.status,
                executed_at=existing.updated_at
            )

        # Find payment by quote_id
        risk_event = db.query(RiskEvent).filter(
            RiskEvent.id == uuid.UUID(request.quote_id)
        ).first()

        if not risk_event:
            raise HTTPException(status_code=404, detail="Quote not found")

        payment = db.query(Payment).filter(
            Payment.id == risk_event.payment_id
        ).first()

        if not payment:
            raise HTTPException(status_code=404, detail="Payment not found")

        if payment.status == "EXECUTED":
            raise HTTPException(status_code=400, detail="Payment already executed")

        # Execute payment
        payment.status = "EXECUTED"
        payment.idempotency_key = idempotency_key
        payment.updated_at = datetime.now(timezone.utc)

        # Log audit event
        audit = AuditLog(
            id=uuid.uuid4(),
            actor=f"user:{payment.user_id}",
            action="EXECUTE_PAYMENT",
            target_id=payment.id,
            payload={
                "quote_id": request.quote_id,
                "risk_tier": risk_event.tier,
                "amount": str(payment.amount)
            }
        )
        db.add(audit)

        db.commit()

        return PaymentExecuteResponse(
            payment_id=str(payment.id),
            status=payment.status,
            executed_at=payment.updated_at
        )

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error executing payment: {str(e)}")
