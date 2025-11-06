"""
Events endpoint router
Handles /events/client for telemetry
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import uuid

from app.core.database import get_db
from app.schemas.payment import ClientEventRequest, ClientEventResponse
from app.models.audit_log import AuditLog

router = APIRouter()


@router.post("/client", response_model=ClientEventResponse)
async def log_client_event(
    request: ClientEventRequest,
    db: Session = Depends(get_db)
):
    """
    Log client-side telemetry event
    Used for tracking user interactions with warnings, CTAs, etc.
    """
    try:
        # Create audit log entry
        audit_id = uuid.uuid4()
        audit = AuditLog(
            id=audit_id,
            actor="client",
            action=request.event,
            target_id=uuid.UUID(request.payment_id) if request.payment_id else None,
            payload=request.meta or {}
        )
        db.add(audit)
        db.commit()

        return ClientEventResponse(
            success=True,
            event_id=str(audit_id)
        )

    except Exception as e:
        db.rollback()
        # Don't fail client requests for telemetry errors
        return ClientEventResponse(
            success=False,
            event_id=""
        )
