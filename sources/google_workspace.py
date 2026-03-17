"""
Shared Google Docs + Drive readonly helpers.
"""

from __future__ import annotations

import os
from collections.abc import Iterable

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDENTIALS_PATH = os.path.join(PROJECT_ROOT, "google_credentials.json")
DOCS_TOKEN_PATH = os.path.join(PROJECT_ROOT, "token.json")
DRIVE_TOKEN_PATH = os.path.join(PROJECT_ROOT, "token_google_drive.json")
DOCS_READONLY_SCOPES = ["https://www.googleapis.com/auth/documents.readonly"]
DRIVE_READONLY_SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
GOOGLE_DOC_MIME_TYPE = "application/vnd.google-apps.document"
GOOGLE_FOLDER_MIME_TYPE = "application/vnd.google-apps.folder"


def _load_credentials(scopes: list[str], token_path: str) -> Credentials:
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, scopes)
        if creds and not creds.has_scopes(scopes):
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                creds = None
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"Google credentials не найдены: {CREDENTIALS_PATH}\n"
                    "Скачайте credentials.json из Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, scopes)
            creds = flow.run_local_server(port=0)

        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, scopes)
            creds = flow.run_local_server(port=0)

        with open(token_path, "w", encoding="utf-8") as token_file:
            token_file.write(creds.to_json())
    return creds


def get_google_docs_service():
    creds = _load_credentials(DOCS_READONLY_SCOPES, DOCS_TOKEN_PATH)
    return build("docs", "v1", credentials=creds)


def get_google_drive_service():
    creds = _load_credentials(DRIVE_READONLY_SCOPES, DRIVE_TOKEN_PATH)
    return build("drive", "v3", credentials=creds)


def get_document(document_id: str) -> dict:
    service = get_google_docs_service()
    return service.documents().get(documentId=document_id).execute()


def get_drive_file(file_id: str, *, fields: Iterable[str] | None = None) -> dict:
    drive = get_google_drive_service()
    selected_fields = ",".join(fields or ["id", "name", "mimeType", "webViewLink", "parents"])
    return drive.files().get(
        fileId=file_id,
        fields=selected_fields,
        supportsAllDrives=True,
    ).execute()


def list_google_docs_in_folder(folder_id: str, *, include_subfolders: bool = False) -> list[dict]:
    drive = get_google_drive_service()
    discovered_docs: list[dict] = []

    def _walk(current_folder_id: str) -> None:
        page_token = None
        while True:
            response = drive.files().list(
                q=f"'{current_folder_id}' in parents and trashed = false",
                fields="nextPageToken, files(id, name, mimeType, webViewLink)",
                pageSize=1000,
                pageToken=page_token,
                includeItemsFromAllDrives=True,
                supportsAllDrives=True,
            ).execute()

            files = response.get("files", [])
            for item in files:
                mime_type = item.get("mimeType", "")
                if mime_type == GOOGLE_DOC_MIME_TYPE:
                    discovered_docs.append(item)
                elif include_subfolders and mime_type == GOOGLE_FOLDER_MIME_TYPE:
                    _walk(item["id"])

            page_token = response.get("nextPageToken")
            if not page_token:
                break

    _walk(folder_id)
    return discovered_docs
