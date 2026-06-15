import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

# Import Base from your database config
from app.models.users import Base

class ContributionStatus(enum.Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class Contribution(Base):
    __tablename__ = "contributions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    # E.g., 'HACKATHON', 'VOLUNTEERING', 'OPEN_SOURCE'
    contribution_type = Column(String, nullable=False) 
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    submission_url = Column(String, nullable=True)
    
    # Scoring fields
    effort_score = Column(Float, nullable=True)
    validator_score = Column(Float, nullable=True)
    final_score = Column(Float, nullable=True)
    
    # Financial linkage
    reward_amount = Column(Integer, nullable=True)
    reward_transaction_id = Column(UUID(as_uuid=True), ForeignKey("ledger_transactions.id"), nullable=True)
    
    status = Column(SQLEnum(ContributionStatus), default=ContributionStatus.PENDING_REVIEW, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class ContributionReview(Base):
    __tablename__ = "contribution_reviews"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    contribution_id = Column(UUID(as_uuid=True), ForeignKey("contributions.id"), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    review_score = Column(Float, nullable=False)
    comments = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))