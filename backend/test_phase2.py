import uuid
import concurrent.futures
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.users import User, UserRole
from app.models.wallets import Wallet, WalletType
from app.models.ledger import LedgerTransaction
from app.services.transaction_manager import process_payment

# Direct database connection
SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://api_worker:super_secure_campus_password@localhost:5432/campus_currency"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def run_stress_test():
    print("\n🚦 INITIATING PHASE 2 - 'BLACK FRIDAY' CONCURRENCY TEST...\n")
    db = SessionLocal()

    # SETUP: Create 1 sender with 1000 coins, 1 receiver with 0 coins
    print("-> Creating test users and wallets...")
    sender = User(name="Stress Sender", email=f"sender_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.STUDENT)
    receiver = User(name="Stress Receiver", email=f"receiver_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.VENDOR)
    db.add_all([sender, receiver])
    db.commit()

    sender_wallet = Wallet(user_id=sender.id, vpa=f"send_{uuid.uuid4()}@pes", wallet_type=WalletType.PERSONAL, available_balance=1000)
    receiver_wallet = Wallet(user_id=receiver.id, vpa=f"recv_{uuid.uuid4()}@pes", wallet_type=WalletType.VENDOR, available_balance=0)
    db.add_all([sender_wallet, receiver_wallet])
    db.commit()

    # THE ATTACK: Fire 10 concurrent requests to send 10 coins each
    print("-> Firing 10 simultaneous transaction requests...")
    
    def worker(idempotency_key):
        # Each thread needs its own database session
        local_db = SessionLocal() 
        try:
            process_payment(local_db, sender.id, receiver.id, 10, idempotency_key)
        except Exception as e:
            pass
        finally:
            local_db.close()

    # Launch 10 threads at the exact same time
    keys = [str(uuid.uuid4()) for _ in range(10)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        executor.map(worker, keys)

    # VERIFICATION
    print("-> Verifying final balances...")
    final_sender_wallet = db.query(Wallet).filter(Wallet.id == sender_wallet.id).first()
    final_receiver_wallet = db.query(Wallet).filter(Wallet.id == receiver_wallet.id).first()
    
    success = True
    if final_sender_wallet.available_balance == 900:
        print("✅ SENDER BALANCE CORRECT (1000 - 100 = 900)")
    else:
        print(f"❌ SENDER BALANCE WRONG: {final_sender_wallet.available_balance}")
        success = False

    if final_receiver_wallet.available_balance == 100:
        print("✅ RECEIVER BALANCE CORRECT (0 + 100 = 100)")
    else:
        print(f"❌ RECEIVER BALANCE WRONG: {final_receiver_wallet.available_balance}")
        success = False

    # TEARDOWN
    print("\n-> Cleaning up database...")
    db.query(LedgerTransaction).filter(LedgerTransaction.created_by.in_([sender.id, receiver.id])).delete(synchronize_session=False)
    db.query(Wallet).filter(Wallet.user_id.in_([sender.id, receiver.id])).delete(synchronize_session=False)
    db.query(User).filter(User.id.in_([sender.id, receiver.id])).delete(synchronize_session=False)
    db.commit()

    if success:
        print("\n🏁 STRESS TEST PASSED: Database perfectly handled concurrent requests without deadlocking.\n")
    else:
        print("\n💥 STRESS TEST FAILED: Race condition detected.\n")

if __name__ == "__main__":
    run_stress_test()