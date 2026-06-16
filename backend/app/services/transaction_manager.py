import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.models.wallets import Wallet
from app.models.ledger import LedgerTransaction, TransactionType, TransactionStatus
from app.models.users import User, UserRole  # <-- Added User models

def process_payment(db: Session, sender_id: uuid.UUID, receiver_id: uuid.UUID, amount: int, idempotency_key: str):
    """
    Safely transfers money between two users, preventing deadlocks and race conditions.
    Enforces RBI Closed PPI Regulatory Compliance.
    """
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero.")
    if sender_id == receiver_id:
        raise ValueError("Cannot send money to yourself.")

    # ---------------------------------------------------------
    # 1. REGULATORY FIREWALL: Check roles before locking funds
    # ---------------------------------------------------------
    users = db.query(User).filter(User.id.in_([sender_id, receiver_id])).all()
    user_map = {str(u.id): u for u in users}
    
    sender_user = user_map.get(str(sender_id))
    receiver_user = user_map.get(str(receiver_id))

    if not sender_user or not receiver_user:
        raise ValueError("Sender or receiver does not exist.")

    # Rule A: Prevent Student-to-Student transfers (Closed PPI Compliance)
    if sender_user.role == UserRole.STUDENT and receiver_user.role == UserRole.STUDENT:
        raise ValueError("Compliance Error: Peer-to-peer student transfers are strictly prohibited.")

    # Rule B: Vendors can only send money to Students (Refunds), not to other Vendors
    if sender_user.role == UserRole.VENDOR and receiver_user.role == UserRole.VENDOR:
        raise ValueError("Compliance Error: Vendors cannot transfer funds to other vendors.")

    # ---------------------------------------------------------
    # 2. THE TURNSTILE: Sort and Lock Wallets
    # ---------------------------------------------------------
    ordered_user_ids = sorted([str(sender_id), str(receiver_id)])
    
    locked_wallets = db.query(Wallet).filter(
        Wallet.user_id.in_(ordered_user_ids)
    ).with_for_update().all()

    wallet_map = {str(w.user_id): w for w in locked_wallets}
    sender_wallet = wallet_map.get(str(sender_id))
    receiver_wallet = wallet_map.get(str(receiver_id))

    if not sender_wallet or not receiver_wallet:
        raise ValueError("One or both wallets do not exist.")

    # ---------------------------------------------------------
    # 3. BALANCE CHECK
    # ---------------------------------------------------------
    if sender_wallet.available_balance < amount:
        raise ValueError("Insufficient funds.")

    try:
        # ---------------------------------------------------------
        # 4. EXECUTE TRANSFER & WRITE RECEIPT
        # ---------------------------------------------------------
        sender_wallet.available_balance -= amount
        receiver_wallet.available_balance += amount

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