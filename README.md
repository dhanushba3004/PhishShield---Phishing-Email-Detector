# 🛡️ PhishShield: Phishing Email Detector

An AI-powered, explainable cybersecurity tool designed to detect phishing, social engineering, and business email compromise (BEC) attacks using a hybrid **NLP Machine Learning + Rule-based Security Heuristics** architecture.

Built with **Python**, **Scikit-Learn**, and **Streamlit**.

---

## 🌟 Key Features

1. **Dual-Engine Threat Detection**:
   - **Machine Learning (NLP)**: TF-IDF vectorization with unigram and bigram extraction + Logistic Regression classifier with balanced class weighting.
   - **Cybersecurity Heuristics**: 12+ real-world security rules analyzing URLs, typosquatted brand names, disposable high-risk TLDs, IP-based URLs, psychological urgency triggers, and sender domain impersonation.
2. **Explainable AI & Visual Threat Reports**:
   - **Threat Gauge**: Composite risk score between 0% and 100%.
   - **Multi-Vector Breakdown**: Independent scores for NLP AI confidence, URL danger, urgency/coercion intensity, and sender authenticity.
   - **In-Text Threat Highlighting**: Suspicious URLs highlighted in red; urgency keywords highlighted in yellow directly in the email preview.
   - **Actionable Security Guidance**: Specific mitigation steps (e.g. block sender, avoid clicking links, report to SOC).
3. **Interactive Streamlit Web Dashboard**:
   - **1-Click Demo Scenarios**: Preloaded real-world phishing attacks (PayPal suspension, urgent CEO gift cards, Netflix payment failure, crypto lottery) and legitimate business communications (sprint notes, Amazon receipts, Zoom invites).
   - **Model Analytics Tab**: Confusion matrix, accuracy, precision, recall, and interactive feature importance charts showing the top keywords that drive phishing classifications.
   - **Architecture & Rules Tab**: Comprehensive breakdown of how detection signals are computed.

---

## 📂 Project Structure

```
phishing-email-detector/
│
├── dataset.py          # Balanced dataset generation & sample templates
├── heuristics.py       # Rule-based cybersecurity indicators (URLs, urgency, sender spoofing)
├── model.py            # ML training pipeline, evaluation metrics & hybrid inference
├── app.py              # Streamlit interactive web dashboard
├── requirements.txt    # Project dependencies
├── README.md           # Documentation & user guide
└── data/
    ├── emails.csv          # Generated balanced dataset
    ├── phishing_model.joblib # Serialized TF-IDF + Classifier pipeline
    └── metrics.joblib      # Model evaluation metrics & feature importances
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
Ensure you have Python 3.10+ installed.

### 2. Navigate to the Project Directory
```powershell
cd "C:\Users\Dhanush B A\.gemini\antigravity\scratch\phishing-email-detector"
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Train the Model & Verify Dataset
```powershell
python model.py
```
*(The model will generate the dataset and save `data/phishing_model.joblib` and `data/metrics.joblib` automatically).*

### 5. Launch the Web Application
```powershell
streamlit run app.py
```
The application will open in your default browser at `http://localhost:8501`.

---

## 🔬 How the Dual-Engine Works

```
   Incoming Email (Sender, Subject, Body)
                     │
       ┌─────────────┴─────────────┐
       ▼                           ▼
[ NLP Machine Learning ]   [ Heuristic Security Engine ]
  • TF-IDF (1-2 N-grams)     • URL Deception & IP Check
  • Logistic Regression      • Brand Typosquatting (paypa1)
  • Semantic Tone Analysis   • High-Risk TLDs (.xyz, .top)
       │                     • Urgency & Pressure Language
       │                     • Sender Impersonation (Free webmail)
       │                           │
       └─────────────┬─────────────┘
                     ▼
         [ Hybrid Blending Engine ]
                     │
       ┌─────────────┼─────────────┐
       ▼             ▼             ▼
   0% - 37%      38% - 67%     68% - 100%
  🟢 SAFE       🟡 SUSPICIOUS   🔴 PHISHING
```

---

## 🛡️ Example Detection Scenarios

| Scenario | Sender | Detected Flags | Verdict |
| :--- | :--- | :--- | :--- |
| **PayPal Phish** | `support@paypa1-update-center.xyz` | Typosquatting (`paypa1`), `.xyz` TLD, "Account limited", "Within 12 hours" | 🔴 **High Risk (95%)** |
| **CEO Fraud (BEC)** | `ceo.urgent.requests@gmail.com` | Free Gmail spoofing CEO, urgent gift card purchase, "strictly confidential" | 🔴 **High Risk (92%)** |
| **Amazon Order** | `auto-confirm@amazon.com` | Official domain, standard order tracking, no coercive deadlines | 🟢 **Safe (4%)** |
| **Sprint Retro** | `sarah.chen@techcorp.com` | Corporate work discussion, normal tone, internal Jira references | 🟢 **Safe (3%)** |

---

## 📄 License
This project is open-source and intended for cybersecurity education and awareness.

## 📸 Project Screenshots

### 1. PhishShield AI Dashboard
![Dashboard](screenshots/phishshield-dashboard.png)

### 2. High-Risk Phishing Email Analysis
![Phishing Analysis](screenshots/phishing-email-high-risk-analysis.png)

### 3. Legitimate Email Detection
![Legitimate Email](screenshots/legitimate-email-safe-analysis.png)

### 4. Dual-Engine Detection Architecture
![Architecture](screenshots/dual-engine-detection-architecture.png)

### 5. Machine Learning Performance & Analytics
![Model Performance](screenshots/model-performance-analytics.png)

### 6. Predictive Keyword Analysis
![Keyword Analysis](screenshots/predictive-keyword-analysis.png)
