"""
Authentication endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, field_validator
from typing import Optional, Dict
import hashlib
import re

from app.database import get_db
from app.models import Deal, UserIntent

router = APIRouter(prefix="/auth", tags=["auth"])

# Simple in-memory user store for MVP (email -> user data)
# NOTE: This is NOT persistent across server restarts, but it
# remembers roles between login/logout within a running server.
user_store: Dict[str, Dict] = {}


def validate_email(email: str) -> str:
    """Simple email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValueError("Invalid email format")
    return email


class UserSignup(BaseModel):
    """User signup schema"""
    email: str
    password: str
    name: str
    wallet_address: str
    role: str  # "vendor" or "user"
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        return validate_email(v)


class UserLogin(BaseModel):
    """User login schema"""
    email: str
    password: str
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        return validate_email(v)


class UserResponse(BaseModel):
    """User response schema"""
    email: str
    name: str
    wallet_address: str
    role: str
    token: str


def hash_password(password: str) -> str:
    """Simple password hashing (for MVP)"""
    return hashlib.sha256(password.encode()).hexdigest()


@router.post("/signup", response_model=UserResponse)
async def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    """
    Sign up as vendor or user
    """
    if user_data.role not in ["vendor", "user"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role must be 'vendor' or 'user'"
        )
    
    # For MVP, we'll use a simple token based on email
    # In production, use proper JWT tokens and a real User table
    token = hashlib.sha256(f"{user_data.email}{user_data.password}".encode()).hexdigest()

    # Store user in in-memory store so we remember role on login
    password_hash = hash_password(user_data.password)
    user_store[user_data.email] = {
        "password_hash": password_hash,
        "name": user_data.name,
        "wallet_address": user_data.wallet_address,
        "role": user_data.role,
    }
    
    return UserResponse(
        email=user_data.email,
        name=user_data.name,
        wallet_address=user_data.wallet_address,
        role=user_data.role,
        token=token
    )


@router.post("/login", response_model=UserResponse)
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Login user
    """
    # For MVP, accept any email/password combination
    # In production, verify against database
    token = hashlib.sha256(f"{login_data.email}{login_data.password}".encode()).hexdigest()
    password_hash = hash_password(login_data.password)

    # If we have the user in memory from signup, trust that as source of truth
    stored = user_store.get(login_data.email)
    if stored:
        # Optional: verify password
        if stored.get("password_hash") != password_hash:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        return UserResponse(
            email=login_data.email,
            name=stored.get("name") or login_data.email.split("@")[0].replace(".", " ").title(),
            wallet_address=stored.get("wallet_address", ""),
            role=stored.get("role", "user"),
            token=token,
        )

    # Fallback: infer role from existing deals/intents if user didn't sign up in this session
    # Determine role based on whether this user has deals (vendor) or intents (user)
    # For MVP, we'll check if they have deals as vendor first, then check intents

    # Check if user has created any deals (vendor) - check by email in vendor_name
    vendor_deal = db.query(Deal).filter(
        Deal.vendor_name.ilike(f"%{login_data.email}%")
    ).first()

    user_intent = db.query(UserIntent).filter(
        UserIntent.user_email == login_data.email
    ).first()

    if vendor_deal:
        role = "vendor"
        wallet_address = vendor_deal.vendor_address or ""
        name = vendor_deal.vendor_name or login_data.email.split("@")[0]
    elif user_intent:
        role = "user"
        wallet_address = user_intent.user_address or ""
        name = user_intent.user_name or login_data.email.split("@")[0]
    else:
        # Default to user for completely new emails
        role = "user"
        wallet_address = ""
        name = login_data.email.split("@")[0]

    # Cache in memory so subsequent logins keep the same role
    user_store[login_data.email] = {
        "password_hash": password_hash,
        "name": name,
        "wallet_address": wallet_address,
        "role": role,
    }

    return UserResponse(
        email=login_data.email,
        name=name.replace(".", " ").title(),
        wallet_address=wallet_address,
        role=role,
        token=token,
    )


@router.get("/me")
async def get_current_user(token: str, db: Session = Depends(get_db)):
    """
    Get current user info (for MVP, just return basic info)
    """
    # In production, verify token and get user from database
    return {
        "email": "user@example.com",
        "name": "User",
        "wallet_address": "",
        "role": "user"
    }

