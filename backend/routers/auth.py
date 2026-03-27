"""
Auth router: Google Sign-In (primary), email/password register/login, Gmail OAuth connect.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db, User
from auth import hash_password, verify_password, create_access_token, get_current_user
from services.gmail_service import get_authorization_url, exchange_code_for_token
from config import FRONTEND_URL

router = APIRouter()


# ── Request/Response schemas ──

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    token: str
    user: dict


# ── Google Sign-In: start ──

@router.get("/google/login")
def google_login():
    """
    Returns the Google OAuth consent URL for sign-in.
    State='google_login' tells the callback this is a sign-in flow (not just Gmail connect).
    """
    auth_url = get_authorization_url(state="google_login")
    return {"auth_url": auth_url}


# ── Google OAuth callback (handles both sign-in and Gmail connect) ──

@router.get("/gmail/callback")
def gmail_callback(code: str, state: str = "", db: Session = Depends(get_db)):
    """
    Google redirects here after user grants consent.
    Two modes based on state:
    - state='google_login': Sign in / create account with Google + connect Gmail
    - state=<user_id>: Just connect Gmail to an existing account
    """
    encrypted_token, google_info = exchange_code_for_token(code)
    google_email = google_info.get("email", "")
    google_name = google_info.get("name", "")

    if state == "google_login":
        # Sign-in flow: find or create user
        user = db.query(User).filter(User.email == google_email).first()

        if not user:
            # Create new user (no password needed for Google sign-in)
            user = User(
                email=google_email,
                hashed_password="",  # Google-only users don't have a password
                full_name=google_name,
                gmail_connected=True,
                gmail_token_encrypted=encrypted_token,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            # Existing user — update Gmail token
            user.gmail_token_encrypted = encrypted_token
            user.gmail_connected = True
            if google_name and not user.full_name:
                user.full_name = google_name
            db.commit()

        # Issue JWT and redirect to frontend with token in URL fragment
        jwt_token = create_access_token(user.id, user.email)
        return RedirectResponse(
            url=f"{FRONTEND_URL}?token={jwt_token}&gmail=connected"
        )

    else:
        # Gmail connect flow: state is the user_id
        if not state:
            raise HTTPException(status_code=400, detail="Missing state parameter")

        user_id = int(state)
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.gmail_token_encrypted = encrypted_token
        user.gmail_connected = True
        db.commit()

        return RedirectResponse(url=f"{FRONTEND_URL}?gmail=connected")


# ── Email/Password Register ──

@router.post("/register", response_model=AuthResponse)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered. Try signing in with Google.")

    user = User(
        email=req.email,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id, user.email)
    return AuthResponse(
        token=token,
        user={"id": user.id, "email": user.email, "full_name": user.full_name, "gmail_connected": False},
    )


# ── Email/Password Login ──

@router.post("/login", response_model=AuthResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not user.hashed_password or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user.id, user.email)
    return AuthResponse(
        token=token,
        user={
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "gmail_connected": user.gmail_connected,
        },
    )


# ── Get current user profile ──

@router.get("/me")
def get_me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "gmail_connected": user.gmail_connected,
    }


# ── Gmail OAuth: connect (for already logged-in users) ──

@router.get("/gmail/connect")
def gmail_connect(user: User = Depends(get_current_user)):
    """
    Returns the Google OAuth consent URL.
    State carries user_id so callback links Gmail to the right account.
    """
    state = str(user.id)
    auth_url = get_authorization_url(state=state)
    return {"auth_url": auth_url}
