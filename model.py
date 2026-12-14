"""
Machine Learning & NLP classification pipeline for Phishing Email Detector.
Trains a TF-IDF + Logistic Regression model and blends with heuristic analysis
for high-accuracy dual-engine phishing detection.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

from dataset import load_dataset
from heuristics import run_heuristic_analysis, highlight_flagged_content

MODEL_DIR = os.path.join(os.path.dirname(__file__), "data")
MODEL_FILE = os.path.join(MODEL_DIR, "phishing_model.joblib")
METRICS_FILE = os.path.join(MODEL_DIR, "metrics.joblib")


def prepare_text(sender: str, subject: str, body: str) -> str:
    """Prepares combined textual input for TF-IDF vectorization."""
    return f"Sender: {sender}\nSubject: {subject}\n\n{body}"


def train_phishing_model():
    """
    Trains the TF-IDF and Logistic Regression model on the dataset.
    Saves the pipeline and evaluation metrics.
    """
    df = load_dataset()
    
    # Feature text
    X_raw = [
        prepare_text(row["sender"], row["subject"], row["body"])
        for _, row in df.iterrows()
    ]
    y = df["label"].values

    X_train_raw, X_test_raw, y_train, y_test = train_test_split(
        X_raw, y, test_size=0.20, random_state=42, stratify=y
    )

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True,
        stop_words="english"
    )

    X_train_vec = vectorizer.fit_transform(X_train_raw)
    X_test_vec = vectorizer.transform(X_test_raw)

    classifier = LogisticRegression(
        C=1.5,
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    )
    classifier.fit(X_train_vec, y_train)

    # Evaluation
    y_pred = classifier.predict(X_test_vec)
    y_prob = classifier.predict_proba(X_test_vec)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred).tolist()
    report = classification_report(y_test, y_pred, output_dict=True)

    # Feature Importance (Top Phishing & Top Legitimate terms)
    feature_names = np.array(vectorizer.get_feature_names_out())
    coefs = classifier.coef_[0]
    
    top_phish_idx = np.argsort(coefs)[-20:][::-1]
    top_legit_idx = np.argsort(coefs)[:20]

    top_phishing_words = [
        {"term": feature_names[i], "weight": round(float(coefs[i]), 3)}
        for i in top_phish_idx
    ]
    top_legit_words = [
        {"term": feature_names[i], "weight": round(float(abs(coefs[i])), 3)}
        for i in top_legit_idx
    ]

    pipeline = {
        "vectorizer": vectorizer,
        "classifier": classifier
    }

    metrics = {
        "accuracy": round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "confusion_matrix": cm,
        "report": report,
        "top_phishing_words": top_phishing_words,
        "top_legit_words": top_legit_words,
        "total_samples": len(df),
        "test_samples": len(y_test)
    }

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(pipeline, MODEL_FILE)
    joblib.dump(metrics, METRICS_FILE)

    print(f"Model trained successfully. Accuracy: {acc:.2%}, F1: {f1:.2%}")
    return pipeline, metrics


def load_model_and_metrics():
    """Loads existing model and metrics, training fresh ones if missing."""
    if not os.path.exists(MODEL_FILE) or not os.path.exists(METRICS_FILE):
        return train_phishing_model()
    
    pipeline = joblib.load(MODEL_FILE)
    metrics = joblib.load(METRICS_FILE)
    return pipeline, metrics


def predict_email(sender: str, subject: str, body: str):
    """
    Dual-engine prediction for an incoming email:
    1. Natural Language Processing (TF-IDF + ML classifier)
    2. Heuristic Security Indicators (URLs, urgency, sender spoofing)
    """
    pipeline, _ = load_model_and_metrics()
    vectorizer = pipeline["vectorizer"]
    classifier = pipeline["classifier"]

    # 1. NLP ML Prediction
    text_input = prepare_text(sender, subject, body)
    text_vec = vectorizer.transform([text_input])
    prob_phish = float(classifier.predict_proba(text_vec)[0][1])
    nlp_score = round(prob_phish * 100.0, 1)

    # 2. Heuristic Rule-Based Security Engine
    heuristics = run_heuristic_analysis(sender, subject, body)
    heur_score = heuristics["heuristic_score"]

    # 3. Hybrid Blending
    # Weighted average: NLP captures semantic tone; Heuristics catch technical deception
    raw_final_score = (0.60 * nlp_score) + (0.40 * heur_score)

    # Safety override rules: if both models spot elevated threat indicators
    if (heur_score >= 60.0 and nlp_score >= 40.0) or (nlp_score >= 68.0 and heur_score >= 35.0):
        final_score = max(raw_final_score, 82.0)
    elif nlp_score >= 85.0:
        final_score = max(raw_final_score, nlp_score)
    elif heur_score >= 75.0:
        final_score = max(raw_final_score, heur_score)
    else:
        final_score = raw_final_score

    final_score = min(100.0, max(0.0, round(final_score, 1)))

    # Classification Tier
    if final_score >= 68.0:
        verdict = "Phishing Email"
        risk_level = "HIGH RISK"
        badge_color = "#E53935"  # Red
        summary = "This email displays clear characteristics of a deceptive phishing attack designed to steal credentials or compromise security."
    elif final_score >= 38.0:
        verdict = "Suspicious Email"
        risk_level = "MEDIUM RISK"
        badge_color = "#FB8C00"  # Orange
        summary = "This email contains ambiguous or urgent signals. Proceed with extreme caution and verify before clicking any links."
    else:
        verdict = "Legitimate Email"
        risk_level = "SAFE / LOW RISK"
        badge_color = "#43A047"  # Green
        summary = "No prominent phishing patterns or malicious deception flags were detected."

    # Actionable Security Recommendations
    recommendations = []
    if final_score >= 68.0:
        recommendations.extend([
            "🛑 Do NOT click any links or download attachments in this email.",
            "🛡️ Report this message to your company IT / Security Operations Team (SOC).",
            "🔒 Never enter passwords, recovery phrases, or credit card numbers on external portals.",
            "🚫 Block and flag the sender's email address.",
        ])
    elif final_score >= 38.0:
        recommendations.extend([
            "⚠️ Verify the sender through a trusted secondary channel (phone, official Slack, or known portal).",
            "🔍 Inspect the destination URL carefully before clicking.",
            "✋ Avoid replying directly with sensitive information or credentials.",
        ])
    else:
        recommendations.extend([
            "✅ Email appears safe for standard communication.",
            "💡 Always remain vigilant for unexpected requests for personal or financial data.",
        ])

    # Highlighted HTML content
    highlighted_body = highlight_flagged_content(
        body,
        heuristics["urgency_phrases"],
        heuristics["urls_detected"]
    )

    return {
        "verdict": verdict,
        "risk_level": risk_level,
        "badge_color": badge_color,
        "final_score": final_score,
        "nlp_score": nlp_score,
        "heuristic_score": heur_score,
        "url_score": heuristics["url_score"],
        "urgency_score": heuristics["urgency_score"],
        "sender_score": heuristics["sender_score"],
        "warnings": heuristics["warnings"],
        "urls_detected": heuristics["urls_detected"],
        "urgency_phrases": heuristics["urgency_phrases"],
        "recommendations": recommendations,
        "summary": summary,
        "highlighted_body": highlighted_body
    }


if __name__ == "__main__":
    train_phishing_model()
