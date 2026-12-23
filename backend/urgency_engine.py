import re


def predict_urgency(subject, body):
    subject = subject or ""
    body = body or ""
    text = f"{subject} {body}".lower()

    score = 0
    reasons = []

    # Critical situations
    critical_words = [
        "hacked",
        "fraud",
        "data breach",
        "security breach",
        "account compromised",
        "unauthorized access",
        "emergency",
        "critical failure",
        "server completely down",
        "ransomware",
        "phishing",
    ]

    # High priority situations
    high_words = [
        "urgent",
        "immediately",
        "as soon as possible",
        "payment failed",
        "payment not received",
        "cannot work",
        "unable to work",
        "system down",
        "server down",
        "service unavailable",
        "login not working",
        "cannot access",
        "unable to access",
        "deadline today",
        "business stopped",
        "production stopped",
        "major issue",
        "action required",
        "important",
        "suspended",
    ]

    # Medium priority situations
    medium_words = [
        "not working",
        "not accessible",
        "access problem",
        "login issue",
        "technical issue",
        "system issue",
        "payment pending",
        "refund pending",
        "customer complaint",
        "delay",
        "problem",
        "issue",
        "error",
        "failed",
        "requesting support",
        "need assistance",
        "follow up",
        "reminder",
        "invoice",
        "update",
    ]

    # Deadline detection
    deadline_words = [
        "today",
        "tomorrow",
        "asap",
        "within 24 hours",
        "deadline",
        "due soon",
        "expires",
        "expiring",
    ]

    def find_matches(keywords, content):
        # Uses word boundaries so short words like "asap" don't match random substrings
        return [
            w for w in keywords
            if re.search(r"\b" + re.escape(w) + r"\b", content)
        ]

    # Check critical indicators (guaranteed Critical if matched)
    found_critical = find_matches(critical_words, text)
    if found_critical:
        points = 70
        score += points
        reasons.append({
            "reason": "Critical risk detected",
            "points": points,
            "evidence": found_critical,
        })

    # Check high indicators (guaranteed High if matched)
    found_high = find_matches(high_words, text)
    if found_high:
        points = min(45 + (len(found_high) - 1) * 5, 65)
        score += points
        reasons.append({
            "reason": "High priority indicators",
            "points": points,
            "evidence": found_high,
        })

    # Check medium indicators (guaranteed Medium if matched)
    found_medium = find_matches(medium_words, text)
    if found_medium:
        points = min(20 + (len(found_medium) - 1) * 5, 40)
        score += points
        reasons.append({
            "reason": "Issue or support request detected",
            "points": points,
            "evidence": found_medium,
        })

    # Check deadline indicators
    found_deadline = find_matches(deadline_words, text)
    if found_deadline:
        points = 20
        score += points
        reasons.append({
            "reason": "Time-sensitive request",
            "points": points,
            "evidence": found_deadline,
        })

    # Bonus if urgent/important words appear directly in the subject line
    subject_lower = subject.lower()
    if any(w in subject_lower for w in ["urgent", "action required", "critical", "emergency", "important"]):
        score += 10
        reasons.append({
            "reason": "Urgent keyword in subject line",
            "points": 10,
            "evidence": [subject],
        })

    score = min(score, 100)

    if score >= 70:
        level = "Critical"
    elif score >= 45:
        level = "High"
    elif score >= 20:
        level = "Medium"
    else:
        level = "Low"

    return {
        "score": score,
        "level": level,
        "reasons": reasons,
    }