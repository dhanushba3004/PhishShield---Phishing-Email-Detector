"""
Streamlit Web Dashboard for Phishing Email Detector.
Provides interactive email threat analysis, keyword highlighting,
explainable risk scoring, and model analytics.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from model import predict_email, load_model_and_metrics, train_phishing_model
from dataset import load_dataset, PHISHING_TEMPLATES, LEGITIMATE_TEMPLATES

# Page Configuration
st.set_page_config(
    page_title="PhishShield - Phishing Email Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #1E88E5 0%, #7B1FA2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #607d8b;
        font-size: 1.05rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 16px;
        border-left: 5px solid #1E88E5;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        margin-bottom: 12px;
    }
    .verdict-box {
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin-bottom: 20px;
        color: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
    }
    .warning-item {
        background: #fff3e0;
        color: #e65100;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 0.95rem;
        border-left: 4px solid #ff9800;
    }
    .email-preview-box {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 18px;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        line-height: 1.6;
    }
</style>
""", unsafe_allow_html=True)

# Pre-load or train model
@st.cache_resource
def get_model():
    return load_model_and_metrics()

pipeline, metrics = get_model()

# Sidebar: Preset Samples & Info
st.sidebar.image("https://img.icons8.com/fluency/96/shield.png", width=64)
st.sidebar.title("PhishShield AI")
st.sidebar.caption("Dual-Engine Cyber Threat Intelligence")

st.sidebar.markdown("---")
st.sidebar.subheader("⚡ Quick Load Demo Emails")

demo_options = {
    "Select an example...": None,
    "🚨 Fake PayPal Account Suspension": {
        "sender": "support@paypa1-update-center.xyz",
        "subject": "Your PayPal account has been limited - Action Required",
        "body": "We noticed unusual activity on your PayPal account. As a security measure, access to your funds and transfers is limited. Please update your billing details and confirm your password by clicking here: https://paypa1-security-desk.xyz/verify-account. You must resolve this within 12 hours or legal actions may be taken."
    },
    "🚨 Urgent CEO Wire / Gift Cards": {
        "sender": "ceo.urgent.requests@gmail.com",
        "subject": "Urgent - Are you at your desk right now?",
        "body": "Hi, I am currently tied up in an offsite executive board meeting and cannot take calls. I need you to handle an urgent request for me right now. Can you purchase 5 Apple Gift Cards worth $200 each for our client appreciation event today? Send me the claim codes as soon as possible. Keep this strictly confidential."
    },
    "🚨 Netflix Payment Declined Scam": {
        "sender": "support@netf1ix-billing-service.com",
        "subject": "Your Netflix membership is on hold - Billing problem",
        "body": "We were unable to process your payment for the next billing cycle of your Netflix subscription. To keep streaming without interruption, please restart your membership by updating your payment card info: http://netflix-member-renew.xyz/update-payment."
    },
    "🚨 FedEx Incomplete Address & Tariff": {
        "sender": "notification@fedex-express-delivery-center.net",
        "subject": "FedEx Express: Action needed for your scheduled delivery",
        "body": "We attempted to deliver your parcel today at 11:42 AM, but no signature was obtained. Reschedule your delivery and download your postal label at: http://fedex-parcel-notice.top/schedule. Tracking number: 7819-2041-0021."
    },
    "🚨 Crypto Lottery Claim Phishing": {
        "sender": "giveaway@binance-crypto-airdrop2026.net",
        "subject": "Congratulations! You won 0.5 BTC in the Binance Crypto Lottery",
        "body": "Your wallet address was selected as the lucky winner of 0.50 Bitcoin ($42,000 USD). Claim your reward now by connecting your MetaMask or TrustWallet to our decentralized claim smart contract: http://binance-airdrop-reward.xyz/claim. Offer expires in 6 hours."
    },
    "🛡️ Sprint Planning Notes (Legitimate)": {
        "sender": "sarah.chen@techcorp.com",
        "subject": "Sprint 42 Retrospective and Planning Notes",
        "body": "Hi team, thanks everyone for joining today's sprint retro. I've updated our Jira backlog with the action items we agreed upon. Key takeaways: we're migrating the authentication service next Tuesday and will freeze deployments on Monday. Please review the ticket descriptions before our standup tomorrow."
    },
    "🛡️ Amazon Order Shipped (Legitimate)": {
        "sender": "auto-confirm@amazon.com",
        "subject": "Your Amazon.com order of 'Python Data Science Handbook' has shipped",
        "body": "Hello Dhanush, your order #112-99214-0012 containing 'Python Data Science Handbook, 2nd Edition' was shipped via UPS. Estimated delivery date: Thursday, November 27. You can track your package directly through your Amazon app or account dashboard under Your Orders."
    },
    "🛡️ GitHub Token Expiration (Legitimate)": {
        "sender": "notifications@github.com",
        "subject": "[GitHub] Your personal access token will expire in 7 days",
        "body": "Hi @developer, your personal access token 'deploy-script-token' is set to expire on December 1, 2026. If you still need this token for CI/CD workflows, please sign in to your GitHub account and generate a replacement under Settings > Developer Settings > Personal access tokens."
    },
    "🛡️ Casual Dinner Plans (Legitimate)": {
        "sender": "priya.sharma@gmail.com",
        "subject": "Dinner this Saturday at 7:30 PM?",
        "body": "Hey Dhanush, hope you're having a good week! A few of us are planning to meet for dinner this Saturday evening around 7:30 PM at the new Italian place near Koramangala. Let me know if you can make it so I can reserve a table."
    }
}

selected_demo = st.sidebar.selectbox("Choose a scenario:", list(demo_options.keys()))

st.sidebar.markdown("---")
st.sidebar.subheader("📈 Model Diagnostics")
st.sidebar.write(f"• **Classifier**: Logistic Regression + TF-IDF")
st.sidebar.write(f"• **Model Accuracy**: `{metrics['accuracy'] * 100:.1f}%`")
st.sidebar.write(f"• **F1-Score**: `{metrics['f1_score'] * 100:.1f}%`")
st.sidebar.write(f"• **Training Corpus**: `{metrics['total_samples']} emails`")
st.sidebar.write(f"• **Security Engine**: NLP + 12 Heuristic Rules")

# Main Content Header
st.markdown('<div class="main-header">🛡️ PhishShield: Phishing Email Detector</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">AI-Powered Email Security & Threat Intelligence Analyzer with Explainable Risk Scoring</div>', unsafe_allow_html=True)

# Tabs
tab_analyzer, tab_metrics, tab_architecture = st.tabs([
    "🔍 Email Threat Analyzer",
    "📊 Model Analytics & Explainability",
    "🧠 Architecture & Detection Rules"
])

# ----------------- TAB 1: ANALYZER -----------------
with tab_analyzer:
    # Determine default values based on demo selection
    demo_data = demo_options.get(selected_demo)
    default_sender = demo_data["sender"] if demo_data else "security-update@paypa1-verify-center.xyz"
    default_subject = demo_data["subject"] if demo_data else "URGENT: Your account has been temporarily restricted"
    default_body = demo_data["body"] if demo_data else "Dear customer, we detected unauthorized access to your account from an unknown device. Your access is temporarily restricted. Verify your credentials within 24 hours at http://paypa1-security-verify.xyz/login to prevent permanent account suspension."

    col_in1, col_in2 = st.columns([1, 1])
    with col_in1:
        sender_input = st.text_input("Sender Email Address", value=default_sender, placeholder="e.g. alerts@bank.com")
    with col_in2:
        subject_input = st.text_input("Email Subject Line", value=default_subject, placeholder="e.g. Immediate action required")

    body_input = st.text_area("Email Body Text", value=default_body, height=150, placeholder="Paste email content here...")

    col_btn, col_reset = st.columns([1, 5])
    with col_btn:
        analyze_clicked = st.button("🚀 Analyze Email", type="primary", use_container_width=True)

    if analyze_clicked or demo_data is not None:
        if not body_input.strip() and not subject_input.strip():
            st.warning("Please provide an email subject or body text to analyze.")
        else:
            with st.spinner("Analyzing email heuristics and language semantics..."):
                result = predict_email(sender_input, subject_input, body_input)

            st.markdown("---")
            st.subheader("📋 Threat Analysis Report")

            # Verdict Banner
            verdict_color = result["badge_color"]
            st.markdown(f"""
            <div class="verdict-box" style="background-color: {verdict_color};">
                <h2 style="margin: 0; font-size: 1.8rem; letter-spacing: 0.5px;">{result['verdict'].upper()} ({result['risk_level']})</h2>
                <p style="margin: 6px 0 0 0; font-size: 1.1rem; opacity: 0.95;">Overall Threat Risk Score: <strong>{result['final_score']}%</strong></p>
                <p style="margin: 4px 0 0 0; font-size: 0.95rem; opacity: 0.90;">{result['summary']}</p>
            </div>
            """, unsafe_allow_html=True)

            # Score Gauge & Breakdown Metrics
            col_gauge, col_scores = st.columns([1.2, 1.8])

            with col_gauge:
                # Gauge Chart with Plotly
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=result["final_score"],
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Composite Threat Score", 'font': {'size': 18}},
                    number={'suffix': "%", 'font': {'size': 32}},
                    gauge={
                        'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                        'bar': {'color': verdict_color},
                        'bgcolor': "white",
                        'borderwidth': 2,
                        'bordercolor': "gray",
                        'steps': [
                            {'range': [0, 38], 'color': "#E8F5E9"},
                            {'range': [38, 68], 'color': "#FFF3E0"},
                            {'range': [68, 100], 'color': "#FFEBEE"}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 70
                        }
                    }
                ))
                fig_gauge.update_layout(height=240, margin=dict(l=10, r=10, t=30, b=10))
                st.plotly_chart(fig_gauge, use_container_width=True)

            with col_scores:
                st.markdown("##### 🔍 Multi-Vector Score Breakdown")
                mcol1, mcol2 = st.columns(2)
                with mcol1:
                    st.metric("🤖 NLP AI Model Score", f"{result['nlp_score']}%",
                              help="Probability predicted by the Machine Learning NLP classifier based on language patterns.")
                    st.metric("🔗 Link & URL Threat", f"{result['url_score']}%",
                              help="Risk assessed from links: IP hosts, suspicious TLDs, typosquatting, deceptive formatting.")
                with mcol2:
                    st.metric("⏳ Urgency & Pressure Score", f"{result['urgency_score']}%",
                              help="Intensity of psychological pressure tactics, artificial deadlines, and fear cues.")
                    st.metric("👤 Sender Authenticity", f"{result['sender_score']}%",
                              help="Evaluates sender domain mismatches, public free webmail impersonation, and brand spoofing.")

            # Red Flags & Warnings
            col_left, col_right = st.columns([1.1, 0.9])

            with col_left:
                st.markdown("##### 🚩 Detected Threat Indicators & Red Flags")
                if result["warnings"]:
                    for w in result["warnings"]:
                        st.markdown(f"<div class='warning-item'>⚠️ {w}</div>", unsafe_allow_html=True)
                else:
                    st.success("✅ No prominent rule-based security violations or deceptive URLs detected.")

                # Highlighted Email Body Preview
                st.markdown("##### 📝 Email Body (Inspected)")
                st.caption("🟡 Yellow highlights indicate urgency/coercive language. 🔴 Red highlights indicate suspicious URLs.")
                st.markdown(f"""
                <div class="email-preview-box">
                    <strong>Subject:</strong> {subject_input}<br>
                    <strong>From:</strong> <code>{sender_input}</code><br>
                    <hr style="margin: 10px 0;">
                    {result['highlighted_body']}
                </div>
                """, unsafe_allow_html=True)

            with col_right:
                st.markdown("##### 🛡️ Actionable Security Recommendations")
                for rec in result["recommendations"]:
                    st.info(rec)

                # Quick threat summary table
                st.markdown("##### 📊 Threat Attributes")
                threat_data = {
                    "Indicator": ["Detected Links", "Urgency Triggers Found", "Sender Domain Risk"],
                    "Count / Status": [
                        f"{len(result['urls_detected'])} URLs",
                        f"{len(result['urgency_phrases'])} phrases",
                        "High Risk" if result['sender_score'] > 30 else "Normal"
                    ]
                }
                st.table(pd.DataFrame(threat_data))

# ----------------- TAB 2: MODEL ANALYTICS -----------------
with tab_metrics:
    st.subheader("📊 Machine Learning Performance & Explainability")
    st.markdown("Detailed evaluation of the TF-IDF and Logistic Regression classification model.")

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Overall Accuracy", f"{metrics['accuracy'] * 100:.2f}%")
    col_m2.metric("Precision", f"{metrics['precision'] * 100:.2f}%")
    col_m3.metric("Recall (Sensitivity)", f"{metrics['recall'] * 100:.2f}%")
    col_m4.metric("F1-Score", f"{metrics['f1_score'] * 100:.2f}%")

    col_cm, col_dist = st.columns([1, 1])

    with col_cm:
        st.markdown("##### 🎯 Confusion Matrix (Test Set)")
        cm = metrics["confusion_matrix"]
        cm_labels = ["Legitimate", "Phishing"]
        fig_cm = px.imshow(
            cm,
            x=cm_labels,
            y=cm_labels,
            text_auto=True,
            color_continuous_scale="Blues",
            labels=dict(x="Predicted Class", y="Actual Class", color="Count")
        )
        fig_cm.update_layout(height=320, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_cm, use_container_width=True)

    with col_dist:
        st.markdown("##### 📦 Dataset Class Distribution")
        df_data = load_dataset()
        counts = df_data["label"].value_counts().rename(index={1: "Phishing", 0: "Legitimate"})
        fig_pie = px.pie(
            values=counts.values,
            names=counts.index,
            color=counts.index,
            color_discrete_map={"Phishing": "#EF5350", "Legitimate": "#66BB6A"},
            hole=0.45
        )
        fig_pie.update_layout(height=320, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown("---")
    st.markdown("##### 🔬 Top Predictive Keywords (Model Feature Importance)")
    st.caption("These words and n-grams carry the highest mathematical weights in driving classification decisions.")

    col_pwords, col_lwords = st.columns(2)

    with col_pwords:
        st.markdown("###### 🚨 Top Phishing-Associated Keywords")
        df_pwords = pd.DataFrame(metrics["top_phishing_words"][:12])
        fig_pw = px.bar(
            df_pwords,
            x="weight",
            y="term",
            orientation="h",
            color="weight",
            color_continuous_scale="Reds",
            labels={"term": "Feature (Word/N-gram)", "weight": "Model Weight"}
        )
        fig_pw.update_layout(yaxis=dict(autorange="reversed"), height=350, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_pw, use_container_width=True)

    with col_lwords:
        st.markdown("###### 🛡️ Top Legitimate-Associated Keywords")
        df_lwords = pd.DataFrame(metrics["top_legit_words"][:12])
        fig_lw = px.bar(
            df_lwords,
            x="weight",
            y="term",
            orientation="h",
            color="weight",
            color_continuous_scale="Greens",
            labels={"term": "Feature (Word/N-gram)", "weight": "Model Weight"}
        )
        fig_lw.update_layout(yaxis=dict(autorange="reversed"), height=350, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_lw, use_container_width=True)

# ----------------- TAB 3: ARCHITECTURE -----------------
with tab_architecture:
    st.subheader("🧠 Dual-Engine Phishing Detection Architecture")
    st.markdown("""
    PhishShield combines two complementary detection layers to catch both sophisticated language deception and technical evasion tactics:
    """)

    col_arch1, col_arch2 = st.columns(2)

    with col_arch1:
        st.markdown("""
        #### 🤖 1. Natural Language Processing (NLP) Engine
        - **Vectorization**: TF-IDF (Term Frequency-Inverse Document Frequency) extracting unigrams and bigrams.
        - **Sublinear Term Scaling**: Dampens the effect of repetitive keywords.
        - **Classifier**: Logistic Regression with balanced class weighting.
        - **Strength**: Understands the subtle semantic tone of urgent requests, fake authority, and social engineering narratives.
        """)

    with col_arch2:
        st.markdown("""
        #### ⚙️ 2. Heuristic Security Rules Engine
        - **Link Analysis**: Inspects URLs for direct IP addresses (e.g. `http://192.168.1.104`), typosquatted domains (`paypa1.com`), and suspicious disposable TLDs (`.xyz`, `.top`, `.tk`).
        - **Urgency Scoring**: Detects psychological pressure cues ("24 hours", "account freeze", "unauthorized transfer").
        - **Sender Verification**: Detects public webmail spoofing (`ceo@gmail.com` requesting gift cards) and brand mismatch.
        """)

    st.markdown("---")
    st.markdown("#### 🎯 Threat Classification Criteria")
    st.markdown("""
    | Threat Level | Score Range | Color Badge | Recommended Action |
    | :--- | :--- | :--- | :--- |
    | **Phishing Attack** | 68% - 100% | 🔴 Red | Immediate isolation, do not click links, report to SOC / IT. |
    | **Suspicious** | 38% - 67% | 🟡 Orange | Secondary verification needed, avoid clicking external links. |
    | **Legitimate** | 0% - 37% | 🟢 Green | Standard business or personal email, safe to read. |
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #9e9e9e; font-size: 0.85rem;'>"
    "PhishShield Phishing Email Detector • Built with Python, Scikit-Learn & Streamlit • Cyber Defense Project"
    "</div>",
    unsafe_allow_html=True
)
