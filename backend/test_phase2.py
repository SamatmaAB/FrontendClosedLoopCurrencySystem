import uuid
from fastapi.testclient import TestClient
from app.main import app
from app.api.deps import get_db
from app.models.users import User
from app.models.wallets import Wallet
from app.models.ledger import LedgerTransaction

client = TestClient(app)

def run_integration_tests():
    print("\n🌐 INITIATING PHASE 2 - END-TO-END INTEGRATION TESTS...\n")
    db = next(get_db())

    # 1. TEST USER 1 REGISTRATION
    print("-> Registering Student 1 via HTTP POST...")
    u1_email = f"integration_s1_{uuid.uuid4()}@pes.edu"
    response = client.post("/api/v1/users/register", json={
        "email": u1_email,
        "name": "Integration Student 1",
        "password": "SecurePassword123!"
    })
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    user1_id = response.json()["id"]
    print("✅ Student 1 created successfully.")

    # 2. TEST USER 2 REGISTRATION
    print("\n-> Registering Student 2 via HTTP POST...")
    u2_email = f"integration_s2_{uuid.uuid4()}@pes.edu"
    response = client.post("/api/v1/users/register", json={
        "email": u2_email,
        "name": "Integration Student 2",
        "password": "SecurePassword123!"
    })
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    user2_id = response.json()["id"]
    print("✅ Student 2 created successfully.")

    # 3. TEST FINANCIAL TRANSFER VIA API
    print("\n-> Executing 50 coin transfer from Student 1 to Student 2...")
    idemp_key = str(uuid.uuid4())
    tx_payload = {
        "sender_id": user1_id,
        "receiver_id": user2_id,
        "amount": 50,
        "idempotency_key": idemp_key
    }
    tx_response = client.post("/api/v1/transactions/send", json=tx_payload)
    assert tx_response.status_code == 200
    print("✅ Transfer endpoint processed request successfully.")

    # 4. TEST THE BOUNCER ON INVALID AMOUNT
    print("\n-> Testing API response to structural violation (Negative Transfer)...")
    bad_payload = tx_payload.copy()
    bad_payload["amount"] = -100
    bad_response = client.post("/api/v1/transactions/send", json=bad_payload)
    assert bad_response.status_code == 422
    print("✅ API successfully returned 422 Unprocessable Entity (Schema blocked it).")

    # TEARDOWN CLEANUP
    print("\n-> Wiping web integration artifacts from database...")
    db.query(LedgerTransaction).filter(LedgerTransaction.created_by.in_([user1_id, user2_id])).delete(synchronize_session=False)
    db.query(Wallet).filter(Wallet.user_id.in_([user1_id, user2_id])).delete(synchronize_session=False)
    db.query(User).filter(User.id.in_([user1_id, user2_id])).delete(synchronize_session=False)
    db.commit()
    
    print("\n🏁 INTEGRATION TESTING COMPLETE. WEB APIS ARE WORKING PERFECTLY.\n")

if __name__ == "__main__":
    run_integration_tests()