"""
Heuristic security analysis engine for phishing detection.
Evaluates rule-based signals: psychological urgency, suspicious link indicators,
sender domain anomalies, and spoofing red flags.
"""

import re
import urllib.parse
from typing import Dict, List, Tuple

# Suspicious TLDs often abused in disposable phishing kits
SUSPICIOUS_TLDS = {
    "xyz", "top", "cc", "tk", "biz", "info", "work", "click", "loan", "zip",
    "country", "buzz", "gq", "cf", "ga", "ml", "rest", "fit"
}

# Brands commonly targeted by phishing campaigns
TARGETED_BRANDS = [
    "paypal", "chase", "wellsfargo", "bankofamerica", "citi",
    "microsoft", "office365", "google", "apple", "netflix",
    "amazon", "spotify", "dhl", "fedex", "usps", "metamask",
    "binance", "docusign", "dropbox", "quickbooks", "instagram"
]

# Typosquatted / leetspeak substitutions
TYPO_PATTERNS = [
    (r"paypa[l1i]", "paypal"),
    (r"micr[o0]s[o0]ft", "microsoft"),
    (r"netf[l1]ix", "netflix"),
    (r"g[o0]{2}g[l1]e", "google"),
    (r"app[l1]e", "apple"),
    (r"we[l1]{2}sfarg[o0]", "wellsfargo"),
    (r"b[o0]a", "bankofamerica"),
    (r"dr[o0]pb[o0]x", "dropbox"),
]

# Urgency and coercion phrases
URGENCY_KEYWORDS = [
    "action required", "immediately", "within 24 hours", "within 12 hours",
    "within 48 hours", "account suspended", "temporarily restricted", "account freeze",
    "unauthorized charge", "unauthorized transaction", "compromised",
    "verify your identity", "confirm your password", "reset your pin",
    "failure to respond", "permanent deletion", "legal action", "penalty",
    "expire in 2 hours", "expires today", "confidential", "keep this strictly confidential",
    "wire transfer", "gift cards", "secret recovery phrase", "claim codes",
    "enable macros", "payment declined", "direct deposit", "social security",
    "act now", "urgent", "security alert", "critical alert"
]

# Free webmail providers
FREE_MAIL_PROVIDERS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "aol.com", "mail.com", "proton.me", "protonmail.com"
}


def extract_urls(text: str) -> List[str]:
    """Extracts all HTTP/HTTPS links from text."""
    url_pattern = r'https?://[^\s<>"]+|www\.[^\s<>"]+'
    return re.findall(url_pattern, text)


def analyze_urls(urls: List[str]) -> Tuple[float, List[str]]:
    """
    Analyzes URLs for security threats.
    Returns:
        (risk_score_0_to_100, list_of_detected_warnings)
    """
    if not urls:
        return 0.0, []

    warnings = []
    score = 0.0

    for url in urls:
        try:
            parsed = urllib.parse.urlparse(url if url.startswith("http") else "http://" + url)
            hostname = (parsed.hostname or "").lower()

            # 1. IP address in hostname (e.g. http://192.168.1.104/...)
            if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", hostname):
                warnings.append(f"Direct IP address used as URL host: `{hostname}` (hides destination domain)")
                score += 45.0

            # 2. Suspicious TLD
            tld = hostname.split(".")[-1] if "." in hostname else ""
            if tld in SUSPICIOUS_TLDS:
                warnings.append(f"High-risk domain extension detected: `.{tld}` on `{hostname}`")
                score += 30.0

            # 3. Typosquatting / brand spoofing check
            for pattern, brand in TYPO_PATTERNS:
                if re.search(pattern, hostname) and brand not in hostname:
                    warnings.append(f"Typosquatted domain mimicking **{brand.title()}**: `{hostname}`")
                    score += 40.0

            # 4. Brand keyword in subdomain/domain with hyphens (e.g., paypa1-update-center.xyz)
            for brand in TARGETED_BRANDS:
                if brand in hostname:
                    # Legitimate domain check
                    legit_domains = [f"{brand}.com", f"{brand}.net", f"{brand}.org", f"{brand}.us", f"{brand}.co"]
                    is_legit = any(hostname == ld or hostname.endswith("." + ld) for ld in legit_domains)
                    if not is_legit:
                        warnings.append(f"Unauthorized use of brand name **{brand.title()}** in domain `{hostname}`")
                        score += 35.0

            # 5. Presence of '@' character in URL (credential / redirection spoofing)
            if "@" in url:
                warnings.append(f"Dangerous URL format containing '@' sign: deception risk in `{url}`")
                score += 40.0

            # 6. Excessive subdomains (e.g. a.b.c.d.com)
            parts = hostname.split(".")
            if len(parts) > 4:
                warnings.append(f"Excessive subdomain nesting ({len(parts)} levels): `{hostname}`")
                score += 15.0

        except Exception:
            pass

    score = min(100.0, score)
    return score, warnings


def analyze_urgency(text: str) -> Tuple[float, List[str]]:
    """
    Evaluates urgency, fear tactics, and coercive language.
    Returns:
        (risk_score_0_to_100, list_of_detected_phrases)
    """
    text_lower = text.lower()
    found_keywords = []

    for kw in URGENCY_KEYWORDS:
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            found_keywords.append(kw)

    # Calculate urgency score based on count and severity
    if not found_keywords:
        return 0.0, []

    # Score ramps up with keyword count
    score = min(100.0, len(found_keywords) * 22.0)
    return score, found_keywords


def analyze_sender(sender: str, subject: str, body: str) -> Tuple[float, List[str]]:
    """
    Inspects sender email address for spoofing and impersonation red flags.
    """
    warnings = []
    score = 0.0

    sender_clean = sender.strip().lower()
    # Extract domain from email (e.g., "name@domain.com")
    email_match = re.search(r'[\w\.-]+@([\w\.-]+)', sender_clean)
    if not email_match:
        return score, warnings

    domain = email_match.group(1).lower()

    # Check 1: Free mail provider impersonating an organization/CEO/Support
    combined_text = (subject + " " + body).lower()
    is_free_mail = any(domain == fmp or domain.endswith("." + fmp) for fmp in FREE_MAIL_PROVIDERS)

    if is_free_mail:
        for brand in TARGETED_BRANDS + ["ceo", "executive", "payroll", "hr", "it helpdesk", "support desk"]:
            # Use word boundary to avoid false substring matches like 'chase' in 'purchase'
            if re.search(r'\b' + re.escape(brand) + r'\b', combined_text) or brand in sender_clean:
                warnings.append(f"Sender uses free public email (`{domain}`) while claiming to represent **{brand.upper()}**")
                score += 45.0
                break

    # Check 2: High-risk TLD in sender domain
    tld = domain.split(".")[-1] if "." in domain else ""
    if tld in SUSPICIOUS_TLDS:
        warnings.append(f"Sender address originates from high-risk TLD `.{tld}`: `{domain}`")
        score += 30.0

    # Check 3: Brand name embedded in spoofed sender domain
    for brand in TARGETED_BRANDS:
        if brand in domain:
            legit_domains = [f"{brand}.com", f"{brand}.net", f"{brand}.org", f"{brand}.co"]
            if not any(domain == ld or domain.endswith("." + ld) for ld in legit_domains):
                warnings.append(f"Sender domain `{domain}` mimics **{brand.title()}** without official authorization")
                score += 40.0

    score = min(100.0, score)
    return score, warnings


def run_heuristic_analysis(sender: str, subject: str, body: str) -> Dict:
    """
    Runs full rule-based heuristic security analysis.
    Returns composite score and detailed red flags.
    """
    full_text = f"{subject}\n{body}"
    urls = extract_urls(full_text)

    url_score, url_warnings = analyze_urls(urls)
    urgency_score, urgency_phrases = analyze_urgency(full_text)
    sender_score, sender_warnings = analyze_sender(sender, subject, body)

    # Weighted composite heuristic score
    # URLs and Sender impersonation carry highest weight
    weights = [
        (url_score, 0.40),
        (urgency_score, 0.35),
        (sender_score, 0.25)
    ]
    composite_score = sum(score * weight for score, weight in weights)

    # Collect all warning signals
    all_warnings = url_warnings + sender_warnings
    if urgency_phrases:
        all_warnings.append(f"High urgency / coercion language detected: {', '.join([f'\"{p}\"' for p in urgency_phrases[:4]])}")

    return {
        "heuristic_score": round(composite_score, 1),
        "url_score": round(url_score, 1),
        "urgency_score": round(urgency_score, 1),
        "sender_score": round(sender_score, 1),
        "urls_detected": urls,
        "urgency_phrases": urgency_phrases,
        "warnings": all_warnings
    }


def highlight_flagged_content(text: str, flagged_phrases: List[str], urls: List[str]) -> str:
    """
    Wraps detected phishing triggers and links in HTML formatting for UI display.
    """
    highlighted = text

    # Highlight URLs
    for url in set(urls):
        highlighted = highlighted.replace(
            url,
            f'<span style="background-color: #ffebe6; color: #bf2600; padding: 2px 6px; border-radius: 4px; font-weight: 600; text-decoration: underline;">{url}</span>'
        )

    # Highlight urgency phrases
    for phrase in sorted(set(flagged_phrases), key=len, reverse=True):
        pattern = re.compile(re.escape(phrase), re.IGNORECASE)
        highlighted = pattern.sub(
            lambda m: f'<span style="background-color: #fff0b3; color: #172b4d; padding: 2px 5px; border-radius: 4px; font-weight: 600; border-bottom: 2px solid #ffab00;">{m.group(0)}</span>',
            highlighted
        )

    return highlighted
