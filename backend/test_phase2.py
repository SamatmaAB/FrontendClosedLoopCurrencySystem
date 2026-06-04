from pydantic import ValidationError
from app.schemas.user import UserCreate

def run_schema_tests():
    print("\n🛡️ INITIATING PHASE 2 - PYDANTIC BOUNCER TESTS...\n")
    
    # TEST 1: The Perfect Payload
    print("-> Testing valid user registration payload...")
    valid_data = {
        "email": "student@pes.edu",
        "name": "Aadish",
        "usn": "PES1UG20CS000",
        "role": "STUDENT",
        "password": "StrongPassword123!"
    }
    try:
        user = UserCreate(**valid_data)
        print("✅ TEST 1 PASSED: Pydantic accepted valid data.")
    except ValidationError:
        print("❌ TEST 1 FAILED: Pydantic rejected valid data.")

    # TEST 2: The Bad Email Attack
    print("\n-> Testing invalid email format...")
    bad_email_data = valid_data.copy()
    bad_email_data["email"] = "student@pes" # Missing the .edu
    try:
        UserCreate(**bad_email_data)
        print("❌ TEST 2 FAILED: Pydantic allowed a fake email to pass!")
    except ValidationError as e:
        print("✅ TEST 2 PASSED: Pydantic blocked invalid email structure.")

    # TEST 3: The Weak Password Attack
    print("\n-> Testing weak password constraints...")
    weak_password_data = valid_data.copy()
    weak_password_data["password"] = "123" # Too short
    try:
        UserCreate(**weak_password_data)
        print("❌ TEST 3 FAILED: Pydantic allowed a 3-character password!")
    except ValidationError as e:
        print("✅ TEST 3 PASSED: Pydantic blocked weak password (min_length works).")

    # TEST 4: The Rogue Role Attack
    print("\n-> Testing illegal role assignment...")
    hacker_data = valid_data.copy()
    hacker_data["role"] = "SUPER_ADMIN" 
    try:
        UserCreate(**hacker_data)
        print("❌ TEST 4 FAILED: Pydantic allowed an illegal role!")
    except ValidationError as e:
        print("✅ TEST 4 PASSED: Pydantic blocked illegal role assignment.")

    print("\n🏁 SCHEMA TESTS COMPLETED.\n")

if __name__ == "__main__":
    run_schema_tests()