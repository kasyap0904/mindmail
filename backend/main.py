import base64
import html
import os
import re
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from backend.classifier import predict_email
from backend.entity_extractor import extract_entities
from backend.gmail_auth import (
    complete_auth,
    create_auth_url,
    get_gmail_service,
)
from backend.router import recommend_route
from backend.similarity import find_related_emails
from backend.urgency_engine import predict_urgency


app = FastAPI(
    title="MailMind AI",
    description="Intelligent Email Prioritization System",
    version="2.0",
)

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173").rstrip("/")
allowed_origins = [frontend_url, "http://localhost:5173"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EmailInput(BaseModel):
    subject: str
    body: str


class BatchEmailInput(BaseModel):
    emails: List[EmailInput]


def analyze_one_email(email: EmailInput):
    subject = email.subject
    body = email.body

    classification = predict_email(subject, body)
    entities = extract_entities(subject, body)
    urgency = predict_urgency(subject, body)
    routing = recommend_route(classification["category"], urgency["level"])
    related = find_related_emails(subject, body)

    return {
        "subject": subject,
        "body": body,
        "classification": classification,
        "entities": entities,
        "urgency": urgency,
        "routing": routing,
        "related_emails": related,
    }


def extract_email_body(payload: dict) -> str:
    plain_text = []
    html_text = []

    def process_parts(part: dict):
        mime_type = part.get("mimeType", "")
        filename = part.get("filename", "")

        # Ignore attachments
        if filename:
            return

        body_data = part.get("body", {}).get("data")

        if body_data:
            decoded_data = base64.urlsafe_b64decode(
                body_data + "=" * (-len(body_data) % 4)
            ).decode("utf-8", errors="replace")

            if mime_type == "text/plain":
                plain_text.append(decoded_data)
            elif mime_type == "text/html":
                html_text.append(decoded_data)

        for sub_part in part.get("parts", []):
            process_parts(sub_part)

    process_parts(payload)

    if plain_text:
        return "\n".join(plain_text)

    if html_text:
        combined_html = "\n".join(html_text)
        clean_text = re.sub(r"<[^>]+>", " ", combined_html)
        return html.unescape(clean_text).strip()

    return "No readable email body found."


@app.get("/")
def home():
    return {
        "message": "Welcome to MailMind AI",
        "status": "Running",
    }


# Single email analysis
@app.post("/analyze")
def analyze_email(email: EmailInput):
    return analyze_one_email(email)


# Multiple email analysis and priority sorting
@app.post("/analyze-batch")
def analyze_batch(data: BatchEmailInput):
    results = [analyze_one_email(email) for email in data.emails]

    priority_order = {
        "Critical": 4,
        "High": 3,
        "Medium": 2,
        "Low": 1,
    }

    results.sort(
        key=lambda item: (
            priority_order.get(item["urgency"]["level"], 0),
            item["urgency"]["score"],
        ),
        reverse=True,
    )

    return {
        "total_emails": len(results),
        "emails": results,
        "message": "Emails successfully sorted by priority",
    }


# Start Gmail OAuth authentication
@app.get("/auth/gmail")
def gmail_login():
    try:
        authorization_url, state = create_auth_url()
        return RedirectResponse(url=authorization_url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Gmail OAuth callback
@app.get("/auth/gmail/callback")
def gmail_callback(code: str, state: str):
    try:
        complete_auth(code, state)
        return RedirectResponse(
            url=f"{os.getenv('FRONTEND_URL', 'http://localhost:5173').rstrip('/')}/?gmail_connected=true",
            status_code=303,
        )
    except Exception as e:
        print("GMAIL AUTH ERROR:", repr(e))
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/gmail/test")
def test_gmail():
    try:
        service = get_gmail_service()
        profile = service.users().getProfile(userId="me").execute()

        return {
            "status": "success",
            "email": profile["emailAddress"],
            "total_messages": profile["messagesTotal"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/gmail/messages")
def get_gmail_messages():
    try:
        service = get_gmail_service()

        results = (
            service.users()
            .messages()
            .list(userId="me", maxResults=10)
            .execute()
        )
        messages = results.get("messages", [])
        email_list = []

        for message in messages:
            email = (
                service.users()
                .messages()
                .get(userId="me", id=message["id"], format="full")
                .execute()
            )

            headers = email.get("payload", {}).get("headers", [])
            email_data = {
                header["name"].lower(): header["value"]
                for header in headers
            }

            body = extract_email_body(email.get("payload", {}))

            email_list.append(
                {
                    "id": message["id"],
                    "from": email_data.get("from", ""),
                    "to": email_data.get("to", ""),
                    "subject": email_data.get("subject", ""),
                    "date": email_data.get("date", ""),
                    "snippet": email.get("snippet", ""),
                    "body": body,
                }
            )

        return {
            "status": "success",
            "count": len(email_list),
            "emails": email_list,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/gmail/analyze")
def analyze_gmail_messages(max_results: int = 10):
    try:
        if not 1 <= max_results <= 50:
            raise HTTPException(
                status_code=400,
                detail="max_results must be between 1 and 50",
            )

        service = get_gmail_service()

        results = (
            service.users()
            .messages()
            .list(userId="me", maxResults=max_results)
            .execute()
        )
        messages = results.get("messages", [])
        analyzed_emails = []

        for message in messages:
            email = (
                service.users()
                .messages()
                .get(userId="me", id=message["id"], format="full")
                .execute()
            )

            headers = email.get("payload", {}).get("headers", [])
            email_data = {
                header["name"].lower(): header["value"]
                for header in headers
            }

            subject = email_data.get("subject", "")
            body = extract_email_body(email.get("payload", {}))

            analysis = analyze_one_email(
                EmailInput(subject=subject, body=body)
            )

            analyzed_emails.append(
                {
                    **analysis,
                    "id": message["id"],
                    "from": email_data.get("from", ""),
                    "to": email_data.get("to", ""),
                    "date": email_data.get("date", ""),
                    "snippet": email.get("snippet", ""),
                }
            )

        priority_order = {
            "Critical": 4,
            "High": 3,
            "Medium": 2,
            "Low": 1,
        }

        analyzed_emails.sort(
            key=lambda item: (
                priority_order.get(item["urgency"]["level"], 0),
                item["urgency"]["score"],
            ),
            reverse=True,
        )

        return {
            "status": "success",
            "total_emails": len(analyzed_emails),
            "emails": analyzed_emails,
            "message": "Gmail emails analyzed successfully!",
        }
    except HTTPException:
        raise
    except Exception as e:
        print("GMAIL ANALYSIS ERROR:", repr(e))
        raise HTTPException(status_code=500, detail=str(e))