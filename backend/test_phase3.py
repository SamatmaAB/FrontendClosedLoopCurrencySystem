import uuid
from datetime import datetime, timezone, timedelta
from app.api.deps import SessionLocal

# Import models
from app.models.users import User, UserRole
from app.models.events import Event, EventParticipation, EventStatus
from app.models.contributions import Contribution, ContributionReview, ContributionStatus
from app.models.reputation import ReputationHistory, ReferenceType

def run_gamification_test():
    print("\n🎮 INITIATING PHASE 3 - GAMIFICATION ARCHITECTURE TEST...\n")
    db = SessionLocal()

    try:
        # 1. SETUP: Create two users
        print("-> Creating Organizer and Student...")
        organizer = User(name="Event Admin", email=f"admin_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.ADMIN)
        student = User(name="Active Student", email=f"student_{uuid.uuid4()}@pes.edu", password_hash="hash", role=UserRole.STUDENT)
        db.add_all([organizer, student])
        db.commit()

        # 2. TEST EVENTS
        print("-> Testing EVENT and PARTICIPATION tables...")
        hackathon = Event(
            title="PES Spring Hackathon",
            description="48-hour coding challenge",
            start_time=datetime.now(timezone.utc) + timedelta(days=1),
            end_time=datetime.now(timezone.utc) + timedelta(days=3),
            status=EventStatus.UPCOMING,
            created_by=organizer.id
        )
        db.add(hackathon)
        db.commit()

        check_in = EventParticipation(
            event_id=hackathon.id,
            user_id=student.id
        )
        db.add(check_in)
        db.commit()
        print("✅ Event linked to Organizer and Student successfully.")

        # 3. TEST CONTRIBUTIONS
        print("-> Testing CONTRIBUTION and REVIEWS tables...")
        open_source_pr = Contribution(
            user_id=student.id,
            contribution_type="OPEN_SOURCE",
            title="Fixed bug in React library",
            submission_url="https://github.com/facebook/react/pull/123",
            status=ContributionStatus.PENDING_REVIEW
        )
        db.add(open_source_pr)
        db.commit()

        admin_review = ContributionReview(
            contribution_id=open_source_pr.id,
            reviewer_id=organizer.id,
            review_score=9.5,
            comments="Excellent code quality. Approved."
        )
        db.add(admin_review)
        db.commit()
        print("✅ Contribution submitted and reviewed successfully.")

        # 4. TEST REPUTATION HISTORY
        print("-> Testing REPUTATION_HISTORY audit log...")
        rep_boost = ReputationHistory(
            user_id=student.id,
            delta=50,
            reason="Approved Open Source Contribution",
            reference_type=ReferenceType.CONTRIBUTION,
            reference_id=open_source_pr.id
        )
        db.add(rep_boost)
        db.commit()
        print("✅ Reputation points successfully logged.")

    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
    
    finally:
        # TEARDOWN: Clean up the test data in reverse order of creation!
        print("\n-> Wiping test data...")
        db.query(ReputationHistory).filter(ReputationHistory.user_id == student.id).delete()
        db.query(ContributionReview).filter(ContributionReview.reviewer_id == organizer.id).delete()
        db.query(Contribution).filter(Contribution.user_id == student.id).delete()
        db.query(EventParticipation).filter(EventParticipation.user_id == student.id).delete()
        db.query(Event).filter(Event.created_by == organizer.id).delete()
        db.query(User).filter(User.id.in_([organizer.id, student.id])).delete()
        
        db.commit()
        db.close()
        print("\n🏁 PHASE 3 DATABASE TEST COMPLETE.\n")

if __name__ == "__main__":
    run_gamification_test()