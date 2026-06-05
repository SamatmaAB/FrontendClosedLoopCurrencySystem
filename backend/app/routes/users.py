from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from app.api.deps import get_db
from app.models.users import User
from app.models.wallets import Wallet, WalletType
from app.schemas.user import UserCreate, UserResponse
from app.core.security import get_password_hash

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # 1. Hash the password before saving
    hashed_password = get_password_hash(user_in.password)

    # 2. Save the user
    new_user = User(
        name=user_in.name,
        email=user_in.email,
        usn=user_in.usn,
        role=user_in.role,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # 3. Automatically provision a fresh wallet for the new user
    new_wallet = Wallet(
        user_id=new_user.id,
        vpa=f"{user_in.name.lower().replace(' ', '')}_{str(uuid.uuid4())[:4]}@pes",
        wallet_type=WalletType.PERSONAL if user_in.role == "STUDENT" else WalletType.VENDOR,
        available_balance=500 # Give them 500 starting campus coins for testing! ***IMPORTANT: In production, this should be 0 and require an initial top-up through a secure process***
    )
    db.add(new_wallet)
    db.commit()

    return new_user