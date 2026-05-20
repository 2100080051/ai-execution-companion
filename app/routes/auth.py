"""Authentication routes for signup, login, and profile."""

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.models import User
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


# Pydantic schemas
class SignupRequest(BaseModel):
    """Signup request schema."""
    email: EmailStr
    password: str
    full_name: str
    
    class Config:
        example = {
            "email": "user@example.com",
            "password": "SecurePass123",
            "full_name": "John Doe"
        }


class LoginRequest(BaseModel):
    """Login request schema."""
    email: EmailStr
    password: str
    
    class Config:
        example = {
            "email": "user@example.com",
            "password": "SecurePass123"
        }


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str
    user_id: int
    email: str
    full_name: str


class UserProfile(BaseModel):
    """User profile schema."""
    id: int
    email: str
    full_name: str
    created_at: str


def get_current_user(token: str, db: Session = Depends(get_db)) -> User:
    """Dependency to get current authenticated user from token."""
    if not token.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format"
        )
    
    token = token.replace("Bearer ", "")
    payload = AuthService.decode_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user = AuthService.get_user_by_id(db, payload["user_id"])
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """Register a new user and return JWT token."""
    # Check if user already exists
    existing_user = AuthService.get_user_by_email(db, request.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    try:
        # Create new user
        user = AuthService.signup_user(db, request.email, request.password, request.full_name)
        
        # Generate token
        token = AuthService.create_access_token(user.id, user.email)
        
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user_id=user.id,
            email=user.email,
            full_name=user.full_name
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token."""
    user = AuthService.login_user(db, request.email, request.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Generate token
    token = AuthService.create_access_token(user.id, user.email)
    
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        email=user.email,
        full_name=user.full_name
    )


@router.get("/profile", response_model=UserProfile)
def get_profile(authorization: str = None, db: Session = Depends(get_db)):
    """Get current user profile."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization header"
        )
    
    user = get_current_user(authorization, db)
    
    return UserProfile(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        created_at=user.created_at.isoformat()
    )
