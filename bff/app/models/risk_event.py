from sqlalchemy import Column, String, DateTime, ForeignKey, Numeric, CheckConstraint, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base
import uuid


class RiskEvent(Base):
    __tablename__ = "risk_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    payment_id = Column(UUID(as_uuid=True), ForeignKey("payments.id", ondelete="CASCADE"), nullable=False)
    tier = Column(String, nullable=False)
    score = Column(Numeric(5, 3), nullable=False)
    sources = Column(JSONB, nullable=False, default=list)
    canonical_reasons = Column(ARRAY(String), nullable=False, default=list)
    cop_result = Column(String, nullable=True)
    explanation = Column(Text, nullable=False)
    policy_version = Column(String, nullable=False)
    features = Column(JSONB, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint("tier IN ('LOW','MEDIUM','HIGH')", name='chk_risk_tier'),
        CheckConstraint("score >= 0 AND score <= 1", name='chk_risk_score'),
        CheckConstraint("cop_result IS NULL OR cop_result IN ('MATCH','CLOSE_MATCH','NO_MATCH','N/A')", name='chk_cop_result'),
    )
