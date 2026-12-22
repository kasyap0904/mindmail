
import re


def extract_entities(subject, body):

    text = subject + " " + body

    # Extract person name
    name_match = re.search(
        r"\b(?:my name is|this is|I am)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",
        text
    )

    person_name = (
        name_match.group(1)
        if name_match else None
    )

    # Extract dates
    dates = re.findall(
        r"\b(?:\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+20\d{2}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|20\d{2}-\d{2}-\d{2})\b",
        text,
        re.IGNORECASE
    )

    # Extract reference numbers
    references = re.findall(
        r"\b(?:MM-\d{4}-\d{5}|TXN[A-Z0-9-]+|INV[-A-Z0-9]+|REF[-A-Z0-9]+)\b",
        text,
        re.IGNORECASE
    )

    # Extract requested actions
    actions = re.findall(
        r"\b(?:please|kindly)\s+([a-z]+(?:\s+[a-z]+){0,5})",
        text,
        re.IGNORECASE
    )

    return {
        "person_name": person_name,
        "dates": list(set(dates)),
        "reference_numbers": list(set(references)),
        "requested_actions": list(set(actions))
    }
