"""
Reformats Google Docs that currently store markdown-like syntax as plain text.

The script reads documents from sources/source_config.json, converts heading/list
markers into native Google Docs formatting, and rewrites the document body.
Markdown tables are converted into readable bullet lists because the current
seed documents contain a single simple SLA table and the Docs API table-writing
path would add a lot of complexity for little value here.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from dataclasses import dataclass
from typing import Literal

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from sources.google_workspace import list_google_docs_in_folder
from src.source_registry import load_source_tree_from_path


SCOPES = ["https://www.googleapis.com/auth/documents"]

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDENTIALS_PATH = os.path.join(PROJECT_ROOT, "google_credentials.json")
TOKEN_PATH = os.path.join(PROJECT_ROOT, "token_google_docs_writer.json")
CONFIG_PATH = os.path.join(PROJECT_ROOT, "sources", "source_config.json")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
ORDERED_LIST_RE = re.compile(r"^\d+\.\s+(.*)$")
UNORDERED_LIST_RE = re.compile(r"^-\s+(.*)$")


@dataclass
class Block:
    kind: Literal["paragraph", "heading", "ul", "ol"]
    text: str | None = None
    level: int | None = None
    items: list[str] | None = None


def get_docs_service():
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"Google credentials not found: {CREDENTIALS_PATH}"
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w", encoding="utf-8") as token_file:
            token_file.write(creds.to_json())

    return build("docs", "v1", credentials=creds)


def load_document_ids(config_path: str) -> list[dict]:
    tree = load_source_tree_from_path(config_path, mode="active")
    entries = tree.get("google_drive", {}).get("entries", [])
    documents: list[dict] = []
    seen_ids: set[str] = set()

    for entry in entries:
        if not entry.get("enabled", True):
            continue

        if entry.get("kind") == "document":
            document_id = str(entry.get("id", "")).strip()
            if document_id and document_id not in seen_ids:
                documents.append({
                    "id": document_id,
                    "title": entry.get("title", document_id),
                    "url": entry.get("url", ""),
                })
                seen_ids.add(document_id)
            continue

        if entry.get("kind") == "folder":
            for document in list_google_docs_in_folder(
                str(entry.get("id", "")).strip(),
                include_subfolders=bool(entry.get("include_subfolders", False)),
            ):
                document_id = str(document.get("id", "")).strip()
                if document_id and document_id not in seen_ids:
                    documents.append({
                        "id": document_id,
                        "title": document.get("name", document_id),
                        "url": document.get("webViewLink", ""),
                    })
                    seen_ids.add(document_id)

    return documents


def extract_paragraphs(document: dict) -> list[str]:
    paragraphs: list[str] = []

    for element in document.get("body", {}).get("content", []):
        paragraph = element.get("paragraph")
        if not paragraph:
            continue

        parts: list[str] = []
        for item in paragraph.get("elements", []):
            text_run = item.get("textRun")
            if text_run:
                parts.append(text_run.get("content", ""))

        text = "".join(parts).strip()
        if text:
            paragraphs.append(text)

    return paragraphs


def summarize_markdown_table(table_lines: list[str]) -> list[str]:
    rows: list[list[str]] = []
    for line in table_lines:
        stripped = line.strip().strip("|")
        cells = [cell.strip() for cell in stripped.split("|")]
        rows.append(cells)

    if len(rows) < 3:
        return table_lines

    header = rows[0]
    data_rows = rows[2:]
    bullets: list[str] = []
    for row in data_rows:
        if len(row) != len(header):
            continue

        label = row[0]
        details = [f"{header[i]} — {row[i]}" for i in range(1, len(row))]
        bullets.append(f"{label}: {'; '.join(details)}.")

    return bullets or table_lines


def parse_blocks(paragraphs: list[str]) -> list[Block]:
    blocks: list[Block] = []
    index = 0

    while index < len(paragraphs):
        text = paragraphs[index]

        if index == 0:
            blocks.append(Block(kind="heading", text=text, level=1))
            index += 1
            continue

        heading_match = HEADING_RE.match(text)
        if heading_match:
            hashes, content = heading_match.groups()
            blocks.append(Block(kind="heading", text=content, level=len(hashes)))
            index += 1
            continue

        if text.startswith("|"):
            table_lines = [text]
            index += 1
            while index < len(paragraphs) and paragraphs[index].startswith("|"):
                table_lines.append(paragraphs[index])
                index += 1

            bullets = summarize_markdown_table(table_lines)
            blocks.append(Block(kind="ul", items=bullets))
            continue

        ordered_items: list[str] = []
        while index < len(paragraphs):
            ordered_match = ORDERED_LIST_RE.match(paragraphs[index])
            if not ordered_match:
                break
            ordered_items.append(ordered_match.group(1))
            index += 1
        if ordered_items:
            blocks.append(Block(kind="ol", items=ordered_items))
            continue

        unordered_items: list[str] = []
        while index < len(paragraphs):
            unordered_match = UNORDERED_LIST_RE.match(paragraphs[index])
            if not unordered_match:
                break
            unordered_items.append(unordered_match.group(1))
            index += 1
        if unordered_items:
            blocks.append(Block(kind="ul", items=unordered_items))
            continue

        blocks.append(Block(kind="paragraph", text=text))
        index += 1

    return blocks


def build_document_payload(blocks: list[Block]) -> tuple[str, list[dict], list[dict]]:
    parts: list[str] = []
    heading_ranges: list[dict] = []
    list_ranges: list[dict] = []
    cursor = 1

    for block in blocks:
        if block.kind in {"paragraph", "heading"}:
            assert block.text is not None
            text = f"{block.text}\n"
            parts.append(text)

            if block.kind == "heading":
                heading_ranges.append(
                    {
                        "startIndex": cursor,
                        "endIndex": cursor + len(block.text),
                        "level": block.level or 1,
                    }
                )

            cursor += len(text)
            continue

        assert block.items is not None
        start_index = cursor
        for item in block.items:
            line = f"{item}\n"
            parts.append(line)
            cursor += len(line)

        list_ranges.append(
            {
                "startIndex": start_index,
                "endIndex": cursor,
                "kind": block.kind,
            }
        )

    return "".join(parts), heading_ranges, list_ranges


def replace_document_content(service, document_id: str, text: str) -> None:
    document = service.documents().get(documentId=document_id).execute()
    end_index = document["body"]["content"][-1]["endIndex"]

    requests = []
    if end_index > 2:
        requests.append(
            {
                "deleteContentRange": {
                    "range": {
                        "startIndex": 1,
                        "endIndex": end_index - 1,
                    }
                }
            }
        )

    requests.append({"insertText": {"location": {"index": 1}, "text": text}})
    service.documents().batchUpdate(
        documentId=document_id, body={"requests": requests}
    ).execute()


def apply_formatting(service, document_id: str, heading_ranges: list[dict], list_ranges: list[dict]) -> None:
    requests: list[dict] = []

    for heading in heading_ranges:
        level = min(heading["level"], 6)
        requests.append(
            {
                "updateParagraphStyle": {
                    "range": {
                        "startIndex": heading["startIndex"],
                        "endIndex": heading["endIndex"],
                    },
                    "paragraphStyle": {
                        "namedStyleType": f"HEADING_{level}",
                    },
                    "fields": "namedStyleType",
                }
            }
        )

    for list_range in list_ranges:
        preset = (
            "NUMBERED_DECIMAL_ALPHA_ROMAN"
            if list_range["kind"] == "ol"
            else "BULLET_DISC_CIRCLE_SQUARE"
        )
        requests.append(
            {
                "createParagraphBullets": {
                    "range": {
                        "startIndex": list_range["startIndex"],
                        "endIndex": list_range["endIndex"],
                    },
                    "bulletPreset": preset,
                }
            }
        )

    if requests:
        service.documents().batchUpdate(
            documentId=document_id, body={"requests": requests}
        ).execute()


def reformat_document(service, document_id: str, expected_title: str | None = None, dry_run: bool = False) -> None:
    document = service.documents().get(documentId=document_id).execute()
    title = document.get("title", expected_title or document_id)
    paragraphs = extract_paragraphs(document)
    blocks = parse_blocks(paragraphs)
    text, heading_ranges, list_ranges = build_document_payload(blocks)

    if dry_run:
        print(f"\n=== {title} ===")
        for block in blocks:
            if block.kind == "heading":
                print(f"[H{block.level}] {block.text}")
            elif block.kind == "paragraph":
                print(f"[P] {block.text}")
            else:
                print(f"[{block.kind.upper()}] {len(block.items or [])} items")
        return

    replace_document_content(service, document_id, text)
    apply_formatting(service, document_id, heading_ranges, list_ranges)
    print(f"Reformatted: {title}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert markdown-like Google Docs content into native Docs formatting."
    )
    parser.add_argument(
        "--config",
        default=CONFIG_PATH,
        help="Path to source_config.json with Google Docs document IDs.",
    )
    parser.add_argument(
        "--doc-id",
        action="append",
        help="Specific Google Doc ID to reformat. Can be repeated.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print detected block structure without modifying documents.",
    )
    args = parser.parse_args()

    service = get_docs_service()
    configured_documents = load_document_ids(args.config)

    if args.doc_id:
        doc_ids = set(args.doc_id)
        documents = [doc for doc in configured_documents if doc["id"] in doc_ids]
        missing = doc_ids.difference({doc["id"] for doc in documents})
        for doc_id in sorted(missing):
            documents.append({"id": doc_id, "title": None})
    else:
        documents = configured_documents

    if not documents:
        raise SystemExit("No Google Docs documents found to reformat.")

    for document in documents:
        reformat_document(
            service,
            document_id=document["id"],
            expected_title=document.get("title"),
            dry_run=args.dry_run,
        )


if __name__ == "__main__":
    main()
