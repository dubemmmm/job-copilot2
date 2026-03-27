"""
Gmail API service — supports per-user web OAuth 2.0 flow.

Two modes:
1. Web OAuth redirect: user clicks "Connect Gmail" → redirected to Google → callback stores token
2. Per-user service: builds Gmail API client from user's stored encrypted token
"""
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from config import GMAIL_CREDENTIALS_FILE, OAUTH_REDIRECT_URI
from services.token_encryption import encrypt_token, decrypt_token

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "openid",
]


# ── Web OAuth Flow (for multi-user) ──

def create_oauth_flow() -> Flow:
    """Create a Google OAuth flow for web server redirect."""
    flow = Flow.from_client_secrets_file(
        GMAIL_CREDENTIALS_FILE,
        scopes=SCOPES,
        redirect_uri=OAUTH_REDIRECT_URI,
    )
    return flow


def get_authorization_url(state: str = "") -> str:
    """Generate the Google consent URL to redirect the user to."""
    flow = create_oauth_flow()
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )
    return auth_url


def exchange_code_for_token(code: str) -> tuple:
    """
    Exchange the authorization code for credentials.
    Returns (encrypted_token, user_info_dict).
    user_info has keys: email, name, picture.
    """
    flow = create_oauth_flow()
    flow.fetch_token(code=code)
    creds = flow.credentials
    encrypted = encrypt_token(creds.to_json())

    # Fetch user profile info from Google
    from googleapiclient.discovery import build as build_svc
    people_svc = build_svc("oauth2", "v2", credentials=creds)
    user_info = people_svc.userinfo().get().execute()

    return encrypted, {
        "email": user_info.get("email", ""),
        "name": user_info.get("name", ""),
        "picture": user_info.get("picture", ""),
    }


# ── Per-User Gmail Service ──

def get_gmail_service_for_user(encrypted_token: str):
    """
    Build a Gmail API service using a user's stored encrypted token.
    Automatically refreshes expired tokens.
    Returns (service, updated_encrypted_token_or_None).
    """
    token_json = decrypt_token(encrypted_token)
    creds = Credentials.from_authorized_user_info(json.loads(token_json), SCOPES)

    updated_token = None
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        updated_token = encrypt_token(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service, updated_token


# ── Shared helpers ──

def search_emails(service, query: str, max_results: int = 50):
    """Search Gmail with a query string and return message IDs."""
    results = service.users().messages().list(
        userId="me", q=query, maxResults=max_results
    ).execute()
    return results.get("messages", [])


def get_email_detail(service, message_id: str) -> dict:
    """Fetch full email details for a given message ID."""
    msg = service.users().messages().get(
        userId="me", id=message_id, format="full"
    ).execute()

    headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
    body = _extract_body(msg.get("payload", {}))

    return {
        "message_id": msg["id"],
        "thread_id": msg.get("threadId", ""),
        "sender": headers.get("From", ""),
        "subject": headers.get("Subject", ""),
        "date": headers.get("Date", ""),
        "body_text": body,
    }


def _extract_body(payload: dict) -> str:
    """Recursively extract plain text body from email payload."""
    import base64

    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

    for part in payload.get("parts", []):
        text = _extract_body(part)
        if text:
            return text

    if payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

    return ""
