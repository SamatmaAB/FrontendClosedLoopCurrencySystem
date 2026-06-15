import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.wallets import Wallet
from app.models.ledger import LedgerTransaction, TransactionType, TransactionStatus

def process_payment(db: Session, sender_id: uuid.UUID, receiver_id: uuid.UUID, amount: int, idempotency_key: str):
    """
    Safely transfers money between two users, preventing deadlocks and race conditions.
    """
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero.")
    if sender_id == receiver_id:
        raise ValueError("Cannot send money to yourself.")

    # 1. THE TURNSTILE: Sort user IDs to prevent deadlocks, then FETCH AND LOCK in a single step.
    # By querying with_for_update() immediately, we guarantee Python never reads stale memory.
    ordered_user_ids = sorted([str(sender_id), str(receiver_id)])
    
    locked_wallets = db.query(Wallet).filter(
        Wallet.user_id.in_(ordered_user_ids)
    ).with_for_update().all()

    # 2. Extract the locked wallets from the query results
    wallet_map = {str(w.user_id): w for w in locked_wallets}
    sender_wallet = wallet_map.get(str(sender_id))
    receiver_wallet = wallet_map.get(str(receiver_id))

    if not sender_wallet or not receiver_wallet:
        raise ValueError("One or both wallets do not exist.")

    # 3. Check balance on the freshly locked database row
    if sender_wallet.available_balance < amount:
        raise ValueError("Insufficient funds.")

    try:
        # 4. Move the money safely in memory
        sender_wallet.available_balance -= amount
        receiver_wallet.available_balance += amount

        # 5. Write the receipt
        transaction = LedgerTransaction(
            transaction_code=f"txn_{uuid.uuid4()}",
            idempotency_key=idempotency_key,
            from_wallet_id=sender_wallet.id,
            to_wallet_id=receiver_wallet.id,
            amount=amount,
            transaction_type=TransactionType.PAYMENT,
            created_by=sender_id,
            status=TransactionStatus.COMPLETED
        )
        
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        return transaction
        
    except IntegrityError:
        db.rollback()
        raise ValueError("Duplicate transaction detected.")
    except Exception as e:
        db.rollback()
        raise e