import os
import hashlib
import json
import zipfile
import tempfile
import pickle
from typing import List, Dict
from config import GOOGLE_CRED, TARGET_DRIVE_FOLDER_ID

from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/documents.readonly"
]

def file_hash(path: str) -> str:
    """Compute SHA256 hash of a file's content."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def text_hash(text: str) -> str:
    """Compute SHA256 hash of text content."""
    h = hashlib.sha256()
    h.update(text.encode('utf-8'))
    return h.hexdigest()


def load_previous_state(path: str) -> dict:
    """Load JSON state from file or return empty dict if missing."""
    if not os.path.exists(path):
        # Create empty JSON file
        with open(path, "w") as f:
            json.dump({}, f)
        return {}
    with open(path, "r") as f:
        return json.load(f)

def get_directory_state(directory: str, base_prefix: str = "") -> tuple[dict, dict, list]:
    """
    Returns a dictionary {filename: file_hash} for all files in a directory.
    Ignores subdirectories.
    """
    state = {}
    virtual_state = {}
    temp_dirs = []
    if not os.path.exists(directory):
        return state

    for filename in os.listdir(directory):
        file_path = os.path.join(directory, filename)
        virtual_path = os.path.join(base_prefix, filename) if base_prefix else filename

        if zipfile.is_zipfile(file_path):
            temp_dir = tempfile.mkdtemp()
            temp_dirs.append(temp_dir)
            
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)

            inner_state, inner_virtual_state, inner_temp_dirs = get_directory_state(temp_dir, virtual_path)

            state.update(inner_state)
            virtual_state.update(inner_virtual_state)
            temp_dirs.extend(inner_temp_dirs)

        elif os.path.isdir(file_path):
            inner_state, inner_virtual_state, inner_temp_dirs = get_directory_state(file_path, virtual_path)
            state.update(inner_state)
            virtual_state.update(inner_virtual_state)
            temp_dirs.extend(inner_temp_dirs)
        else:
            state[file_path] = (file_hash(file_path), virtual_path if virtual_path else None)
            virtual_state[virtual_path] = file_hash(file_path)

    return state, virtual_state, temp_dirs

def save_state(state: dict, path: str):
    """Save state dict as pretty JSON to a file."""
    with open(path, "w") as f:
        json.dump(state, f, indent=2)

def chunk_text(text: str, chunk_size: int = 500) -> List[str]:
    """
    Split text into chunks of approximately chunk_size words.
    """
    words = text.split()
    return [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]

def get_google_docs_state():
    """
    Returns { 'Google Doc Name': content_hash } for all Google Docs
    in the authenticated user's Drive.
    """
    creds = _get_credentials()
    drive_service = build("drive", "v3", credentials=creds)
    docs_service = build("docs", "v1", credentials=creds)

    state = {}
    raw_text = {}

    page_token = None
    query = f"'{TARGET_DRIVE_FOLDER_ID}' in parents and mimeType='application/vnd.google-apps.document'"
    while True:
        results = drive_service.files().list(
            q=query,
            fields="nextPageToken, files(id, name)",
            pageToken=page_token
        ).execute()

        for f in results.get("files", []):
            doc_id = f["id"]
            doc_name = f["name"]

            # Fetch doc content
            try:
                doc = docs_service.documents().get(documentId=doc_id).execute()
                content = []
                for elem in doc.get("body", {}).get("content", []):
                    if "paragraph" in elem:
                        for el in elem["paragraph"].get("elements", []):
                            if "textRun" in el:
                                content.append(el["textRun"].get("content", ""))
                full_text = "".join(content)
                uri = f"gdoc://{doc_name}-{doc_id}"
                state[uri] = text_hash(full_text)
                raw_text[uri] = full_text
                
            except Exception as e:
                print(f"Error fetching {doc_name} ({doc_id}): {e}")

        page_token = results.get("nextPageToken", None)
        if not page_token:
            break

    return state, raw_text

def _get_credentials() -> "google.auth.credentials.Credentials":
    """
    Loads OAuth credentials from token.pickle if available, otherwise
    runs the auth flow and saves credentials for future use.
    """
    creds = None
    token_path = "token.pickle"

    if os.path.exists(token_path):
        with open(token_path, "rb") as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(GOOGLE_CRED, SCOPES)
            creds = flow.run_local_server(port=8080)
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    return creds
