from app.core.security import get_password_hash, verify_password

def run_crypto_tests():
    print("\n🔐 INITIATING PHASE 2 - CRYPTOGRAPHY TESTS...\n")
    
    test_password = "SuperSecretCampusPassword2026!"
    
    # TEST 1: The Scramble Test
    print("-> Hashing password...")
    hashed = get_password_hash(test_password)
    
    if hashed != test_password and hashed.startswith("$2b$"):
        print(f"✅ TEST 1 PASSED: Password successfully scrambled into: {hashed[:15]}...")
    else:
        print("❌ TEST 1 FAILED: Password was not hashed correctly.")
        return

    # TEST 2: The Verification Test
    print("\n-> Verifying correct password...")
    is_valid = verify_password(test_password, hashed)
    
    if is_valid:
        print("✅ TEST 2 PASSED: System successfully verified the correct password.")
    else:
        print("❌ TEST 2 FAILED: System rejected the correct password.")

    # TEST 3: The Intruder Test
    print("\n-> Verifying incorrect password...")
    is_intruder_blocked = not verify_password("WrongPassword123", hashed)
    
    if is_intruder_blocked:
        print("✅ TEST 3 PASSED: System successfully blocked an incorrect password.")
    else:
        print("❌ TEST 3 FAILED: System allowed an incorrect password to pass!")

    print("\n🏁 CRYPTOGRAPHY TESTS COMPLETED.\n")

if __name__ == "__main__":
    run_crypto_tests()