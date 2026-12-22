
def predict_urgency(subject, body):

    text = (subject + " " + body).lower()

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
        "server completely down"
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
        "major issue"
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
        "follow up"
    ]

    # Check critical indicators
    found = [w for w in critical_words if w in text]

    if found:
        score += 50

        reasons.append({
            "reason": "Critical risk detected",
            "points": 50,
            "evidence": found
        })

    # Check high indicators
    found = [w for w in high_words if w in text]

    if found:
        score += 30

        reasons.append({
            "reason": "High priority indicators",
            "points": 30,
            "evidence": found
        })

    # Check medium indicators
    found = [w for w in medium_words if w in text]

    if found:
        score += 15

        reasons.append({
            "reason": "Issue or support request detected",
            "points": 15,
            "evidence": found
        })

    # Deadline detection
    deadline_words = [
        "today",
        "tomorrow",
        "asap",
        "within 24 hours",
        "deadline"
    ]

    found = [w for w in deadline_words if w in text]

    if found:
        score += 15

        reasons.append({
            "reason": "Time-sensitive request",
            "points": 15,
            "evidence": found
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
        "reasons": reasons
    }
