from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import uuid
from datetime import datetime

# 1. The Base: Properties shared across all user requests
class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=2, max_length=50)
    usn: Optional[str] = None
    
    # We restrict roles to exactly these three strings
    role: str = Field("STUDENT", pattern="^(STUDENT|VENDOR|ADMIN)$")

# 2. The Input: Used when a user registers (Requires a strong password)
class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters long")

# 3. The Output: Used when sending data back to the frontend
class UserResponse(UserBase):
    id: uuid.UUID
    reputation_score: int
    status: str
    created_at: datetime

    class Config:
        # Crucial: Tells Pydantic how to read your SQLAlchemy database models
        from_attributes = True