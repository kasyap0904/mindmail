
import pandas as pd

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "emails.csv"


def find_related_emails(subject, body):

    df = pd.read_csv(DATA_PATH).fillna("")

    email_texts = (
        df["subject"].astype(str)
        + " "
        + df["body"].astype(str)
    ).tolist()

    new_email = subject + " " + body

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    matrix = vectorizer.fit_transform(
        email_texts + [new_email]
    )

    similarities = cosine_similarity(
        matrix[-1],
        matrix[:-1]
    ).flatten()

    top_indices = similarities.argsort()[::-1][:5]

    results = []

    for index in top_indices:

        score = similarities[index]

        if score >= 0.12:

            row = df.iloc[index]

            results.append({
                "email_id": row["email_id"],
                "subject": row["subject"],
                "category": row["category"],
                "similarity": round(float(score), 3)
            })

    return results
