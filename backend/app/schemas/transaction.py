from pydantic import BaseModel, Field
import uuid
from datetime import datetime

# Input: What the frontend sends when initiating a payment
class TransactionCreate(BaseModel):
    sender_id: uuid.UUID
    receiver_id: uuid.UUID
    amount: int = Field(..., gt=0, description="Amount must be greater than zero")
    idempotency_key: str = Field(..., min_length=1)

# Output: What we send back to confirm the receipt
class TransactionResponse(BaseModel):
    id: uuid.UUID
    transaction_code: str
    amount: int
    transaction_type: str
    created_at: datetime

    class Config:
        from_attributes = True