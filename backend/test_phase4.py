from app.schemas.contribution import ReviewCreate, ContributionSubmit
from pydantic import ValidationError

def test_pydantic_bouncers():
    print("\n🛡️ INITIATING PHASE 4 - PYDANTIC BOUNCER TEST...\n")

    # 1. Testing the ReviewCreate Schema
    print("-> Attempting to submit an invalid review score (-5.0)...")
    try:
        bad_review = ReviewCreate(review_score=-5.0, comments="This is terrible!")
        print("❌ FAIL: Pydantic allowed a negative score!")
    except ValidationError as e:
        print("✅ PASS: Pydantic successfully blocked the negative score.")
        # Print the exact error Pydantic generates
        print(f"   Error details: {e.errors()[0]['msg']}")

    # 2. Testing the ContributionSubmit Schema
    print("\n-> Attempting to submit a fake URL...")
    try:
        bad_contribution = ContributionSubmit(
            contribution_type="HACKATHON",
            title="My Project",
            submission_url="not-a-real-url"
        )
        print("❌ FAIL: Pydantic allowed a fake URL!")
    except ValidationError as e:
        print("✅ PASS: Pydantic successfully blocked the invalid URL format.")
        print(f"   Error details: {e.errors()[0]['msg']}")

    print("\n🏁 SCHEMA TEST COMPLETE.\n")

if __name__ == "__main__":
    test_pydantic_bouncers()