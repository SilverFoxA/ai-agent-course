"""Sign in to Gmail once in the browser, then reuse the saved token."""
import pathlib

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

HERE = pathlib.Path(__file__).parent

# Ask for the least the tools need, nothing more.
SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",   # read mail
    "https://www.googleapis.com/auth/gmail.compose",    # write drafts
]


def connect(scopes=SCOPES, token="token.json"):
    path = HERE / token
    creds = None
    if path.exists():
        creds = Credentials.from_authorized_user_file(str(path), scopes)
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:   # apps in Testing: tokens last 7 days
            creds = None
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(HERE / "credentials.json"), scopes)
        creds = flow.run_local_server(port=0)
    path.write_text(creds.to_json())
    return build("gmail", "v1", credentials=creds)
