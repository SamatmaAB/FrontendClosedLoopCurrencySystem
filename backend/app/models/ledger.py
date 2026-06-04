import enum
import uuid
from sqlalchemy import Column, String, Integer, Enum, DateTime, func, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from app.db.base import Base

class TransactionType(str, enum.Enum):
    PAYMENT = "PAYMENT"
    REWARD = "REWARD"
    REFUND = "REFUND"
    MINT = "MINT"

class TransactionStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REVERTED = "REVERTED"

class ReferenceType(str, enum.Enum):
    EVENT = "EVENT"
    CONTRIBUTION = "CONTRIBUTION"
    SYSTEM = "SYSTEM"
    NONE = "NONE"

class LedgerTransaction(Base):
    __tablename__ = "ledger_transactions"
    __table_args__ = (
        # DB-level lock preventing zero or negative transfers
        CheckConstraint('amount > 0', name='check_amount_positive'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    transaction_code = Column(String, unique=True, index=True, nullable=False)
    idempotency_key = Column(String, unique=True, index=True, nullable=False)
    
    # Nullable for MINT transactions (creating new money out of thin air)
    from_wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=True)
    to_wallet_id = Column(UUID(as_uuid=True), ForeignKey("wallets.id"), nullable=False)
    
    amount = Column(Integer, nullable=False)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING)
    
    reference_type = Column(Enum(ReferenceType), default=ReferenceType.NONE)
    reference_id = Column(UUID(as_uuid=True), nullable=True)
    description = Column(String, nullable=True)
    
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())