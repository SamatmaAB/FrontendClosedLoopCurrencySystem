import enum
import uuid
from sqlalchemy import Column, String, Integer, Enum, DateTime, func, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base

class WalletType(str, enum.Enum):
    PERSONAL = "PERSONAL"
    VENDOR = "VENDOR"
    EVENT_POOL = "EVENT_POOL"
    SYSTEM = "SYSTEM"

class WalletStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"
    CLOSED = "CLOSED"

class Wallet(Base):
    __tablename__ = "wallets"
    __table_args__ = (
        # DB-level lock preventing negative balances
        CheckConstraint('available_balance >= 0', name='check_balance_positive'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    vpa = Column(String, unique=True, index=True, nullable=False)
    wallet_type = Column(Enum(WalletType), nullable=False)
    available_balance = Column(Integer, default=0, nullable=False)
    status = Column(Enum(WalletStatus), default=WalletStatus.ACTIVE)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Establish relationship back to the user
    owner = relationship("User", back_populates="wallets")