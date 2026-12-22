
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "emails.csv"
MODEL_PATH = ROOT / "models" / "email_classifier.joblib"


def train_model():

    print("Loading email dataset...")

    df = pd.read_csv(DATA_PATH).fillna("")

    X = df["subject"].astype(str) + " " + df["body"].astype(str)
    y = df["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print("Training AI classifier...")

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=10000,
                stop_words="english"
            )
        ),
        (
            "classifier",
            LogisticRegression(max_iter=1500)
        )
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\nMODEL RESULTS")
    print("----------------------")

    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("\nConfusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=sorted(y.unique())
        )
    )

    # Save trained model

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print("\nModel successfully saved!")


def predict_email(subject, body):

    model = joblib.load(MODEL_PATH)

    text = subject + " " + body

    probabilities = model.predict_proba([text])[0]

    best_index = probabilities.argmax()

    return {
        "category": model.classes_[best_index],
        "confidence": round(
            float(probabilities[best_index]) * 100, 2
        )
    }


if __name__ == "__main__":
    train_model()
