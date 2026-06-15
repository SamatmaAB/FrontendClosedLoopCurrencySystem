from pydantic import BaseModel, Field, ConfigDict, HttpUrl
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.contributions import ContributionStatus

# ---------------------------------------
# Input Schemas (What the frontend sends)
# ---------------------------------------
class ContributionSubmit(BaseModel):
    contribution_type: str = Field(..., examples=["OPEN_SOURCE", "VOLUNTEERING", "CLUB_LEADERSHIP"])
    title: str = Field(..., min_length=3, max_length=100, examples=["React Bug Fix PR"])
    description: Optional[str] = Field(None, max_length=1000)
    submission_url: Optional[HttpUrl] = Field(None, description="Link to GitHub PR, Google Drive proof, etc.")

class ReviewCreate(BaseModel):
    # Enforces a score strictly between 0.0 and 10.0
    review_score: float = Field(..., ge=0.0, le=10.0, examples=[9.5])
    comments: Optional[str] = Field(None, max_length=500, examples=["Excellent code quality. Approved."])

# ---------------------------------------
# Output Schemas (What the API returns)
# ---------------------------------------
class ContributionResponse(BaseModel):
    id: UUID
    user_id: UUID
    contribution_type: str
    title: str
    description: Optional[str] = None
    submission_url: Optional[str] = None
    status: ContributionStatus
    final_score: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ReviewResponse(BaseModel):
    id: UUID
    contribution_id: UUID
    reviewer_id: UUID
    review_score: float
    comments: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)