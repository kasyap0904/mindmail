
from pathlib import Path

from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

BASE_DIR = Path(__file__).resolve().parent.parent

CLIENT_FILE = BASE_DIR / "script" / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

REDIRECT_URI = "http://localhost:8000/auth/gmail/callback"

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly"
]

# Store PKCE verifiers by OAuth state
pending_flows = {}


def create_auth_url():

    flow = Flow.from_client_secrets_file(
        str(CLIENT_FILE),
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    authorization_url, state = flow.authorization_url(
        access_type="offline",
        prompt="consent",
        code_challenge_method="S256"
    )

    verifier = flow.code_verifier

    if not verifier:
        raise ValueError("PKCE code verifier was not generated")

    pending_flows[state] = verifier

    print("OAuth state created:", bool(state))
    print("PKCE verifier saved:", bool(verifier))

    return authorization_url, state


def complete_auth(code, state):

    verifier = pending_flows.get(state)

    if not verifier:
        raise ValueError(
            "OAuth state or PKCE verifier missing. Start login again."
        )

    flow = Flow.from_client_secrets_file(
        str(CLIENT_FILE),
        scopes=SCOPES,
        state=state,
        redirect_uri=REDIRECT_URI
    )

    # Restore the original PKCE verifier
    flow.code_verifier = verifier

    print("PKCE verifier restored:", bool(flow.code_verifier))

    flow.fetch_token(code=code)

    credentials = flow.credentials

    TOKEN_FILE.write_text(credentials.to_json())

    pending_flows.pop(state, None)

    return True


def get_gmail_service():

    if not TOKEN_FILE.exists():
        raise ValueError("Gmail authentication required")

    credentials = Credentials.from_authorized_user_file(
        str(TOKEN_FILE),
        SCOPES
    )

    if not credentials.valid:
        if credentials.expired and credentials.refresh_token:
            from google.auth.transport.requests import Request

            credentials.refresh(Request())

            TOKEN_FILE.write_text(credentials.to_json())

        else:
            raise ValueError("Please authenticate Gmail again")

    return build("gmail", "v1", credentials=credentials)
