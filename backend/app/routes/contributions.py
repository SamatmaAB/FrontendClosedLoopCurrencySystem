from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timezone
import uuid

from app.api.deps import get_db
from app.models.contributions import Contribution, ContributionReview, ContributionStatus
from app.models.users import User, UserRole
from app.schemas.contribution import ContributionSubmit, ReviewCreate, ContributionResponse, ReviewResponse
from app.services.reputation_engine import apply_contribution_review

router = APIRouter(prefix="/contributions", tags=["contributions"])


@router.post("/", response_model=ContributionResponse, status_code=status.HTTP_201_CREATED)
def submit_contribution(
    contribution_in: ContributionSubmit,
    db: Session = Depends(get_db),
    current_user_id: uuid.UUID = None  # In production, extract from JWT token
):
    """
    Submit a new contribution for review.
    Only students can submit contributions.
    
    Args:
        contribution_in: ContributionSubmit schema with type, title, description, submission_url
        db: Database session
        current_user_id: The ID of the user submitting the contribution
    
    Returns:
        ContributionResponse with the created contribution in PENDING_REVIEW status
    """
    if not current_user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Verify the user exists
    user = db.query(User).filter(User.id == current_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Create the new contribution
    new_contribution = Contribution(
        id=uuid.uuid4(),
        user_id=current_user_id,
        contribution_type=contribution_in.contribution_type,
        title=contribution_in.title,
        description=contribution_in.description,
        submission_url=str(contribution_in.submission_url) if contribution_in.submission_url else None,
        status=ContributionStatus.PENDING_REVIEW,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc)
    )
    
    db.add(new_contribution)
    db.commit()
    db.refresh(new_contribution)
    
    return new_contribution


@router.get("/{contribution_id}", response_model=ContributionResponse)
def get_contribution(
    contribution_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific contribution by ID.
    
    Args:
        contribution_id: The ID of the contribution to retrieve
        db: Database session
    
    Returns:
        ContributionResponse with the contribution details
    """
    contribution = db.query(Contribution).filter(Contribution.id == contribution_id).first()
    
    if not contribution:
        raise HTTPException(status_code=404, detail="Contribution not found")
    
    return contribution


@router.get("/", response_model=list[ContributionResponse])
def list_contributions(
    db: Session = Depends(get_db),
    status_filter: str = None,
    skip: int = 0,
    limit: int = 20
):
    """
    List all contributions with optional status filtering.
    
    Args:
        db: Database session
        status_filter: Optional filter by status (PENDING_REVIEW, APPROVED, REJECTED)
        skip: Number of records to skip (default 0)
        limit: Maximum number of records to return (default 20)
    
    Returns:
        List of ContributionResponse objects
    """
    query = db.query(Contribution)
    
    if status_filter:
        try:
            status_enum = ContributionStatus[status_filter]
            query = query.filter(Contribution.status == status_enum)
        except KeyError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {', '.join([s.name for s in ContributionStatus])}"
            )
    
    contributions = query.order_by(Contribution.created_at.desc()).offset(skip).limit(limit).all()
    
    return contributions


@router.post("/{contribution_id}/review", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def review_contribution(
    contribution_id: uuid.UUID,
    review_in: ReviewCreate,
    db: Session = Depends(get_db),
    current_user_id: uuid.UUID = None  # In production, extract from JWT token and verify ADMIN role
):
    """
    Submit a review for a contribution (admin-only endpoint).
    This endpoint calculates the final score, updates reputation, and transitions the contribution status.
    
    Args:
        contribution_id: The ID of the contribution being reviewed
        review_in: ReviewCreate schema with review_score and optional comments
        db: Database session
        current_user_id: The ID of the admin user reviewing (should be verified as ADMIN)
    
    Returns:
        ReviewResponse with the review details
    
    Raises:
        404: If contribution or reviewer not found
        400: If contribution is not in PENDING_REVIEW status
        403: If reviewer is not an admin
    """
    if not current_user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    # Verify the reviewer exists and is an admin
    reviewer = db.query(User).filter(User.id == current_user_id).first()
    if not reviewer:
        raise HTTPException(status_code=404, detail="Reviewer not found")
    
    if reviewer.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Only admins can review contributions"
        )
    
    # Verify the contribution exists
    contribution = db.query(Contribution).filter(Contribution.id == contribution_id).first()
    if not contribution:
        raise HTTPException(status_code=404, detail="Contribution not found")
    
    # Only allow reviews of contributions in PENDING_REVIEW status
    if contribution.status != ContributionStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot review a contribution with status {contribution.status.value}"
        )
    
    # Create the review record
    review = ContributionReview(
        id=uuid.uuid4(),
        contribution_id=contribution_id,
        reviewer_id=current_user_id,
        review_score=review_in.review_score,
        comments=review_in.comments,
        created_at=datetime.now(timezone.utc)
    )
    
    db.add(review)
    db.flush()  # Flush to get the review ID without committing yet
    
    # Apply the review logic: calculate final score, update reputation, update contribution status
    # This function handles all the business logic in a single transaction
    updated_contribution = apply_contribution_review(
        db=db,
        contribution=contribution,
        review=review,
        contribution_in=review_in
    )
    
    # Commit the entire transaction (review + reputation updates)
    db.commit()
    db.refresh(review)
    
    return review


@router.get("/{contribution_id}/reviews", response_model=list[ReviewResponse])
def get_contribution_reviews(
    contribution_id: uuid.UUID,
    db: Session = Depends(get_db)
):
    """
    Retrieve all reviews for a specific contribution.
    
    Args:
        contribution_id: The ID of the contribution
        db: Database session
    
    Returns:
        List of ReviewResponse objects
    """
    # Verify contribution exists
    contribution = db.query(Contribution).filter(Contribution.id == contribution_id).first()
    if not contribution:
        raise HTTPException(status_code=404, detail="Contribution not found")
    
    reviews = db.query(ContributionReview).filter(
        ContributionReview.contribution_id == contribution_id
    ).order_by(ContributionReview.created_at).all()
    
    return reviews
