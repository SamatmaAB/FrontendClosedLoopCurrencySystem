import uuid
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

# Import the models you built
from app.models.users import User, UserRole, UserStatus
from app.models.wallets import Wallet, WalletType
from app.models.ledger import LedgerTransaction, TransactionType

# Connect directly to the Docker database
SQLALCHEMY_DATABASE_URL = "postgresql+psycopg2://api_worker:super_secure_campus_password@localhost:5432/campus_currency"
engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

def run_security_tests():
    print("\n🛡️ INITIATING PHASE 1 DATABASE SECURITY TESTS...\n")
    
    # SETUP: Create fake users and wallets for the test
    print("-> Setting up test environment...")
    student = User(name="Test Student", email=f"student_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.STUDENT)
    vendor = User(name="Test Vendor", email=f"vendor_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.VENDOR)
    db.add_all([student, vendor])
    db.commit()

    student_wallet = Wallet(user_id=student.id, vpa=f"test_{uuid.uuid4()}@pes", wallet_type=WalletType.PERSONAL, available_balance=100)
    vendor_wallet = Wallet(user_id=vendor.id, vpa=f"test_{uuid.uuid4()}@pes", wallet_type=WalletType.VENDOR, available_balance=0)
    db.add_all([student_wallet, vendor_wallet])
    db.commit()

    # ==========================================
    # TEST 1: The Negative Amount Attack
    # ==========================================
    try:
        hack_attempt = LedgerTransaction(
            transaction_code=str(uuid.uuid4()),
            idempotency_key=str(uuid.uuid4()),
            from_wallet_id=student_wallet.id,
            to_wallet_id=vendor_wallet.id,
            amount=-500,  # <-- ROGUE DEVELOPER TRYING TO STEAL COINS
            transaction_type=TransactionType.PAYMENT,
            created_by=student.id
        )
        db.add(hack_attempt)
        db.commit()
        print("❌ TEST 1 FAILED: The database accepted a negative amount!")
    except IntegrityError:
        db.rollback() # Database protected itself, roll back the error state
        print("✅ TEST 1 PASSED: Database successfully blocked negative transaction amount (CHECK constraint works).")

    # ==========================================
    # TEST 1.5: The Zero-Coin Spam Attack (Boundary Test)
    # ==========================================
    try:
        zero_hack = LedgerTransaction(
            transaction_code=f"txn_{uuid.uuid4()}",
            idempotency_key=f"idemp_{uuid.uuid4()}",
            from_wallet_id=student_wallet.id,
            to_wallet_id=vendor_wallet.id,
            amount=0,  # <-- ROGUE SCRIPT TRYING TO SPAM THE LEDGER
            transaction_type=TransactionType.PAYMENT,
            created_by=student.id
        )
        db.add(zero_hack)
        db.commit()
        print("❌ TEST 1.5 FAILED: The database accepted a 0 coin transaction!")
    except IntegrityError:
        db.rollback() # Roll back the error state so the next test can run
        print("✅ TEST 1.5 PASSED: Database successfully blocked zero-value transaction (Boundary CHECK works).")
        
    # ==========================================
    # TEST 2: The Double-Spend (Idempotency) Attack
    # ==========================================
    shared_key = f"idemp_{uuid.uuid4()}"
    
    # First legit payment
    legit_payment = LedgerTransaction(
        transaction_code=f"txn_{uuid.uuid4()}",
        idempotency_key=shared_key,
        from_wallet_id=student_wallet.id,
        to_wallet_id=vendor_wallet.id,
        amount=10,
        transaction_type=TransactionType.PAYMENT,
        created_by=student.id
    )
    db.add(legit_payment)
    db.commit()

    try:
        # App lags, sends the exact same payment request again
        duplicate_payment = LedgerTransaction(
            transaction_code=f"txn_{uuid.uuid4()}",
            idempotency_key=shared_key, # <-- REUSING THE SAME KEY
            from_wallet_id=student_wallet.id,
            to_wallet_id=vendor_wallet.id,
            amount=10,
            transaction_type=TransactionType.PAYMENT,
            created_by=student.id
        )
        db.add(duplicate_payment)
        db.commit()
        print("❌ TEST 2 FAILED: Database allowed the same idempotency key twice! Double-spend occurred.")
    except IntegrityError:
        db.rollback()
        print("✅ TEST 2 PASSED: Database blocked duplicate idempotency key (UNIQUE constraint works).")

    # ==========================================
    # TEST 3: The Soft-Delete Audit Check
    # ==========================================
    student.status = UserStatus.ALUMNI
    db.commit()
    
    verify_student = db.query(User).filter(User.id == student.id).first()
    if verify_student and verify_student.status == UserStatus.ALUMNI:
        print("✅ TEST 3 PASSED: User converted to ALUMNI status. Audit history remains intact instead of being deleted.")
    else:
        print("❌ TEST 3 FAILED: User was physically deleted or status failed to update.")

    # TEARDOWN: Clean up the test data
    print("\n-> Cleaning up test data...")
    db.query(LedgerTransaction).filter(LedgerTransaction.created_by.in_([student.id, vendor.id])).delete(synchronize_session=False)
    db.query(Wallet).filter(Wallet.user_id.in_([student.id, vendor.id])).delete(synchronize_session=False)
    db.query(User).filter(User.id.in_([student.id, vendor.id])).delete(synchronize_session=False)
    db.commit()
    
    print("🏁 ALL TESTS COMPLETED.\n")

if __name__ == "__main__":
    run_security_tests()