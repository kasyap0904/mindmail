
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

from backend.classifier import predict_email
from backend.entity_extractor import extract_entities
from backend.urgency_engine import predict_urgency
from backend.similarity import find_related_emails
from backend.router import recommend_route


app = FastAPI(
    title="MailMind AI",
    description="Intelligent Email Prioritization System",
    version="2.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"]
)


class EmailInput(BaseModel):
    subject: str
    body: str


class BatchEmailInput(BaseModel):
    emails: List[EmailInput]


def analyze_one_email(email):

    subject = email.subject
    body = email.body

    classification = predict_email(subject, body)

    entities = extract_entities(subject, body)

    urgency = predict_urgency(subject, body)

    routing = recommend_route(
        classification["category"],
        urgency["level"]
    )

    related = find_related_emails(subject, body)

    return {
        "subject": subject,
        "body": body,
        "classification": classification,
        "entities": entities,
        "urgency": urgency,
        "routing": routing,
        "related_emails": related
    }


@app.get("/")
def home():

    return {
        "message": "Welcome to MailMind AI",
        "status": "Running"
    }


# Single email analysis
@app.post("/analyze")
def analyze_email(email: EmailInput):

    return analyze_one_email(email)


# Multiple email analysis and priority sorting
@app.post("/analyze-batch")
def analyze_batch(data: BatchEmailInput):

    results = []

    for email in data.emails:

        analysis = analyze_one_email(email)

        results.append(analysis)

    # Priority ranking
    priority_order = {
        "Critical": 4,
        "High": 3,
        "Medium": 2,
        "Low": 1
    }

    # Sort highest priority first
    results.sort(
        key=lambda item: (
            priority_order.get(
                item["urgency"]["level"], 0
            ),
            item["urgency"]["score"]
        ),
        reverse=True
    )

    return {
        "total_emails": len(results),
        "emails": results,
        "message": "Emails successfully sorted by priority"
    }
