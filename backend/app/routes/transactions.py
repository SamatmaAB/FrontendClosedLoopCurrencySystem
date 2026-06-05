from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.services.transaction_manager import process_payment

router = APIRouter(prefix="/transactions", tags=["transactions"])

@router.post("/send", response_model=TransactionResponse, status_code=status.HTTP_200_OK)
def send_currency(tx_in: TransactionCreate, db: Session = Depends(get_db)):
    try:
        # Route the request payload directly to your secure transaction manager
        transaction = process_payment(
            db=db,
            sender_id=tx_in.sender_id,
            receiver_id=tx_in.receiver_id,
            amount=tx_in.amount,
            idempotency_key=tx_in.idempotency_key
        )
        return transaction
    except ValueError as e:
        # Catch any structural rules broken (insufficient funds, duplicate key, etc.)
        raise HTTPException(status_code=400, detail=str(e))