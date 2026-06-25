from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.auth.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.auth.utils import create_token, current_user, hash_password, verify_password
from app.database import User, get_db

router = APIRouter(prefix="/auth", tags=["auth"])


def public_user(user: User) -> dict:
    return {"id": user.id, "name": user.name, "email": user.email}


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(name=payload.name, email=payload.email, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_token(user), user=public_user(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return TokenResponse(access_token=create_token(user), user=public_user(user))


@router.get("/me")
def me(user: User = Depends(current_user)):
    return public_user(user)
