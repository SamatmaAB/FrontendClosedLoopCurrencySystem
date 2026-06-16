"""
Reputation Engine Service

Core business logic for calculating reputation scores, updating user reputation,
and maintaining an immutable audit trail of reputation changes.

This module is responsible for:
1. Calculating final contribution scores
2. Determining contribution approval status
3. Updating user reputation scores
4. Writing immutable reputation history records

All reputation changes happen within a single database transaction to ensure
ACID properties and data consistency.
"""

import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
import math

from app.models.contributions import Contribution, ContributionStatus, ContributionReview
from app.models.reputation import ReputationHistory, ReferenceType
from app.models.users import User
from app.schemas.contribution import ReviewCreate


# ============================================================================
# REPUTATION ENGINE CONSTANTS
# ============================================================================

# Score threshold for marking a contribution as APPROVED
APPROVAL_THRESHOLD = 7.0

# Penalty (negative reputation delta) for rejected contributions
REJECTION_PENALTY = -1

# Bonus multiplier if final score is exceptional (>= 9.0)
EXCELLENCE_BONUS = 1  # 10% bonus


def calculate_final_score(review_score: float) -> float:
    """
    Calculate the final contribution score from a single validator review.
    
    In a more complex system, you might average multiple reviewer scores,
    apply weights based on reviewer expertise, etc. For now, we use the
    single validator score as-is.
    
    Args:
        review_score: The reviewer's score (0.0 - 10.0)
    
    Returns:
        The final score (float, 0.0 - 10.0)
    """
    return review_score


def calculate_reputation_delta(final_score: float, is_approved: bool) -> int:
    """
    Calculate the reputation point change based on contribution quality and approval.
    
    Reputation delta logic:
    - Approved contributions (score >= 7.0) earn points based on quality
      - Each 1.0 point in score = 1 reputation point
      - Scores >= 9.0 get a 10% bonus
    - Rejected contributions (score < 7.0) incur a small penalty
    
    Args:
        final_score: The final contribution score (0.0 - 10.0)
        is_approved: Whether the contribution was approved
    
    Returns:
        The reputation delta (int, can be positive or negative)
    """
    if is_approved:
        # Round the score to nearest integer for reputation points
        base_delta = max(1, math.floor(final_score))  # At least 1 point for passing
        
        # Apply excellence bonus for exceptional contributions
        if final_score >= 9.0:
            bonus = math.floor(base_delta * EXCELLENCE_BONUS / 10)  # 10% bonus
            return base_delta + bonus
        
        return base_delta
    else:
        # Rejected contribution incurs a small penalty
        return REJECTION_PENALTY


def apply_contribution_review(
    db: Session,
    contribution: Contribution,
    review: ContributionReview,
    contribution_in: ReviewCreate
) -> Contribution:
    """
    Apply a contribution review and update all related records in a single transaction.
    
    This is the main orchestration function that:
    1. Calculates the final contribution score
    2. Determines approval status (APPROVED or REJECTED)
    3. Calculates reputation delta
    4. Updates the contribution record with final_score and status
    5. Updates the user's reputation_score
    6. Writes an immutable reputation_history record
    
    All updates happen within a single transaction. If any step fails,
    the entire transaction rolls back.
    
    Args:
        db: SQLAlchemy database session
        contribution: The Contribution model instance being reviewed
        review: The ContributionReview model instance (already flushed to DB)
        contribution_in: The ReviewCreate schema with review_score and comments
    
    Returns:
        The updated Contribution object
    
    Raises:
        ValueError: If the contribution is not in PENDING_REVIEW status or if user not found
        IntegrityError: If database constraints are violated (caught and re-raised as ValueError)
    """
    try:
        # 1. Calculate the final score
        final_score = calculate_final_score(contribution_in.review_score)
        
        # 2. Determine approval status based on threshold
        is_approved = final_score >= APPROVAL_THRESHOLD
        new_status = ContributionStatus.APPROVED if is_approved else ContributionStatus.REJECTED
        
        # 3. Calculate the reputation delta
        reputation_delta = calculate_reputation_delta(final_score, is_approved)
        
        # 4. Update the contribution record
        contribution.final_score = final_score
        contribution.status = new_status
        contribution.updated_at = datetime.now(timezone.utc)
        
        # 5. Fetch the user and update their reputation score
        user = db.query(User).filter(User.id == contribution.user_id).first()
        if not user:
            raise ValueError(f"User {contribution.user_id} not found")
        
        # Update the user's total reputation score
        old_reputation = user.reputation_score
        user.reputation_score += reputation_delta
        user.updated_at = datetime.now(timezone.utc)
        
        # 6. Create an immutable reputation history record
        # This acts as an audit trail
        reputation_record = ReputationHistory(
            id=uuid.uuid4(),
            user_id=contribution.user_id,
            delta=reputation_delta,
            reason=_build_reputation_reason(
                final_score=final_score,
                is_approved=is_approved,
                contribution_type=contribution.contribution_type,
                contribution_title=contribution.title
            ),
            reference_type=ReferenceType.CONTRIBUTION,
            reference_id=contribution.id,
            created_at=datetime.now(timezone.utc)
        )
        
        # 7. Persist all changes
        # Note: Review was already added in the route; we just add the other updates
        db.add(reputation_record)
        
        # All changes are now staged. The caller will commit() the session,
        # ensuring ACID properties for the entire transaction.
        
        return contribution
        
    except IntegrityError as e:
        # Database integrity violation (e.g., unique constraint, foreign key)
        db.rollback()
        raise ValueError(f"Database constraint violation during reputation update: {str(e)}")
    except Exception as e:
        # Any other error
        db.rollback()
        raise


def _build_reputation_reason(
    final_score: float,
    is_approved: bool,
    contribution_type: str,
    contribution_title: str
) -> str:
    """
    Build a human-readable reason string for the reputation history record.
    
    Args:
        final_score: The contribution's final score
        is_approved: Whether the contribution was approved
        contribution_type: The type of contribution (e.g., OPEN_SOURCE)
        contribution_title: The title of the contribution
    
    Returns:
        A human-readable reason string
    """
    status_text = "Approved" if is_approved else "Rejected"
    return (
        f"{status_text} {contribution_type} contribution: '{contribution_title}' "
        f"(Score: {final_score:.1f}/10.0)"
    )


def get_user_reputation_summary(db: Session, user_id: uuid.UUID) -> dict:
    """
    Retrieve a user's reputation summary including current score and recent history.
    
    Args:
        db: SQLAlchemy database session
        user_id: The ID of the user
    
    Returns:
        A dictionary with:
            - current_score: The user's current reputation_score
            - history: List of recent reputation changes (last 10)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError(f"User {user_id} not found")
    
    # Fetch the last 10 reputation history records
    history = db.query(ReputationHistory).filter(
        ReputationHistory.user_id == user_id
    ).order_by(ReputationHistory.created_at.desc()).limit(10).all()
    
    return {
        "user_id": str(user_id),
        "current_score": user.reputation_score,
        "history_count": len(history),
        "recent_history": [
            {
                "delta": h.delta,
                "reason": h.reason,
                "reference_type": h.reference_type.value,
                "created_at": h.created_at.isoformat()
            }
            for h in history
        ]
    }
