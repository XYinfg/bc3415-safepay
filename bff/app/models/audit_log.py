from sqlalchemy import Column, String, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor = Column(String, nullable=False)  # 'system' or 'user:{id}'
    action = Column(String, nullable=False)  # e.g., 'SHOW_WARNING','CLICK_COOL_OFF','EXECUTE_PAYMENT'
    target_id = Column(UUID(as_uuid=True), nullable=True)  # e.g., payment_id
    payload = Column(JSONB, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
