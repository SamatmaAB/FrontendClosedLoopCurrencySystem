import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID

# Import Base from your database config
from app.models.users import Base

class ReferenceType(enum.Enum):
    EVENT = "EVENT"
    CONTRIBUTION = "CONTRIBUTION"
    SYSTEM = "SYSTEM"

class ReputationHistory(Base):
    __tablename__ = "reputation_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # Delta represents the change. Positive for gaining points, negative for losing points.
    delta = Column(Integer, nullable=False)
    reason = Column(String, nullable=False)
    
    # What caused this point change?
    reference_type = Column(SQLEnum(ReferenceType, name="reputation_ref_type"), nullable=False)    
    
    # The exact ID of the Event or Contribution that triggered this
    reference_id = Column(UUID(as_uuid=True), nullable=True)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))