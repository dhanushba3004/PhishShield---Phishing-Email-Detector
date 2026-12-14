"""
Dataset generation and loading module for Phishing Email Detector.
Creates a comprehensive, balanced dataset of real-world phishing scenarios
and legitimate email communications for training and evaluation.
"""

import os
import random
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_FILE = os.path.join(DATA_DIR, "emails.csv")

PHISHING_TEMPLATES = [
    # Banking & Financial
    {
        "sender": "alerts@security-chasebank-verify.com",
        "subject": "URGENT: Suspicious transaction detected on your debit card",
        "body": "Dear customer, we detected an unauthorized charge of $1,429.99 from an unrecognized location on your checking account. Your account has been temporarily restricted to protect your assets. To prevent permanent suspension and restore full access, verify your identity immediately: http://chase-security-verify.net/login. Failure to respond within 24 hours will lead to account freeze.",
    },
    {
        "sender": "support@paypa1-update-center.xyz",
        "subject": "Your PayPal account has been limited - Action Required",
        "body": "We noticed unusual activity on your PayPal account. As a security measure, access to your funds and transfers is limited. Please update your billing details and confirm your password by clicking here: https://paypa1-security-desk.xyz/verify-account. You must resolve this within 12 hours or legal actions may be taken.",
    },
    {
        "sender": "tax-refund@irs-internal-portal-notice.org",
        "subject": "IRS Notice: Pending Tax Refund Payment of $2,450.00",
        "body": "Official Internal Revenue Service Notification: You are eligible to receive a tax refund of $2,450.00 from tax filing corrections. Click the secure link below to submit your direct deposit banking details and SSN: http://192.168.1.104/irs-refund/claim.php. Failure to claim within 48 hours results in forfeit of funds.",
    },
    {
        "sender": "wells-fargo-fraud@security-alert-online.com",
        "subject": "Security Alert: New device logged into your Wells Fargo account",
        "body": "A new device (iPhone 14, Moscow, Russia) just accessed your online banking portal. If this was not you, lock your credentials and reset your PIN immediately by visiting http://wellsfargo-access-lockout.com/auth. Do not ignore this alert.",
    },
    {
        "sender": "billing@bankofamerica-customer-auth.co",
        "subject": "Notice: Wire transfer pending your manual confirmation",
        "body": "A wire transfer of $8,750.00 to an international beneficiary is awaiting your approval. If you did not authorize this wire, click here to cancel transaction and secure your account: http://boa-wire-cancel.com/dispute. Action required within 60 minutes.",
    },

    # Credentials & Security / Account Takeover
    {
        "sender": "admin@micros0ft-office365-helpdesk.com",
        "subject": "Microsoft 365: Your password expires today",
        "body": "Your corporate Microsoft Office 365 password will expire in 2 hours. Keep your current password and avoid losing email access by confirming your domain credentials here: http://login-microsoftonline-verify.cc/renew. All unverified accounts will be archived.",
    },
    {
        "sender": "security-team@google-accounts-security-desk.com",
        "subject": "Critical Security Alert: Password compromised",
        "body": "Google detected that your password was exposed in a public data breach. Someone in Ukraine attempted to log in to your account. Secure your account right away by clicking: http://google-safety-check.tk/auth/reset. Verify your identity with phone SMS.",
    },
    {
        "sender": "appleid-support@icloud-verification-services.com",
        "subject": "Your Apple ID has been locked for security reasons",
        "body": "Your Apple ID was used to purchase an iPhone 15 Pro on the Apple Store Singapore. If you did not make this purchase, your account has been locked. Unlock your Apple ID and verify credit card information: http://apple-id-verify.top/unlock.html.",
    },
    {
        "sender": "no-reply@instagram-copyright-infringement-case.com",
        "subject": "Instagram Copyright Violation Notice - Account Deletion in 24 Hours",
        "body": "A copyright violation report has been lodged against photos on your Instagram profile. If you believe this is an error, submit an appeal immediately: http://instagram-appeal-center.net/form. Failure to appeal within 24 hours will result in permanent deletion.",
    },
    {
        "sender": "support@dropb0x-sharing-cloud.net",
        "subject": "Important: Confidential DocuSign Document shared with you",
        "body": "Human Resources has sent you an encrypted PDF via Dropbox / DocuSign. Click here to review and electronically sign: http://dropbox-shared-document-auth.xyz/view?doc=salary_adjustment. Sign in with your corporate email password to view.",
    },

    # Executive / CEO / Spear Phishing
    {
        "sender": "ceo.urgent.requests@gmail.com",
        "subject": "Urgent - Are you at your desk right now?",
        "body": "Hi, I am currently tied up in an offsite executive board meeting and cannot take calls. I need you to handle an urgent request for me right now. Can you purchase 5 Apple Gift Cards worth $200 each for our client appreciation event today? Send me the claim codes as soon as possible. Keep this strictly confidential.",
    },
    {
        "sender": "executive-board@internal-company-review.com",
        "subject": "CONFIDENTIAL: Acquisition wire transfer request",
        "body": "Please find attached instructions for a highly confidential strategic vendor down-payment of $45,000. Do not discuss this with the rest of the finance team as the NDA has not cleared. Transfer the funds to the escrow account details provided in the link: http://escrow-payment-direct.cc/invoice.",
    },
    {
        "sender": "hr-payroll@corporate-benefits-portal.com",
        "subject": "Mandatory: Direct Deposit and Tax Form Update for 2026",
        "body": "All employees are required to verify their current direct deposit routing numbers and bank accounts for upcoming quarterly bonus payments. Submit your details today at: http://payroll-portal-verification.org/login. Failure to update may delay your paycheck.",
    },

    # Package Delivery & Logistics
    {
        "sender": "tracking@usps-customs-clearance-desk.com",
        "subject": "USPS: Delivery failure - Incomplete delivery address for parcel #US984214",
        "body": "Your package cannot be delivered due to an incorrect street number and unpaid customs tariff ($2.95). Update your delivery address and pay the fee to reschedule delivery: http://usps-redelivery-address.xyz/track. If unpaid within 48 hours, package will be returned to sender.",
    },
    {
        "sender": "notification@fedex-express-delivery-center.net",
        "subject": "FedEx Express: Action needed for your scheduled delivery",
        "body": "We attempted to deliver your parcel today at 11:42 AM, but no signature was obtained. Reschedule your delivery and download your postal label at: http://fedex-parcel-notice.top/schedule. Tracking number: 7819-2041-0021.",
    },
    {
        "sender": "support@dhl-express-shipment-tracker.com",
        "subject": "DHL: Clearance fee pending for incoming package from London",
        "body": "Your shipment with tracking ID DHL-88319 is on hold at customs clearance. A handling surcharge of $4.50 is required before local dispatch. Click here to clear your item: http://dhl-clearance-online.cc/payment.",
    },

    # Subscription, E-Commerce & Streaming
    {
        "sender": "support@netf1ix-billing-service.com",
        "subject": "Your Netflix membership is on hold - Billing problem",
        "body": "We were unable to process your payment for the next billing cycle of your Netflix subscription. To keep streaming without interruption, please restart your membership by updating your payment card info: http://netflix-member-renew.xyz/update-payment.",
    },
    {
        "sender": "order-update@amazon-order-verification-alert.com",
        "subject": "Amazon Order #114-88921-9921: Payment Declined for PlayStation 5",
        "body": "Your order for Sony PlayStation 5 Console ($499.99) cannot be shipped due to payment authorization failure. If you did not place this order, someone may be using your account. Cancel this order immediately at: http://amazon-account-dispute.biz/orders.",
    },
    {
        "sender": "billing@spotify-premium-renewal-notice.com",
        "subject": "Spotify Premium: Payment method expired - Restore access now",
        "body": "Your Spotify Premium family subscription has expired. Update your credit card details within 24 hours to avoid losing your playlists and offline downloads: http://spotify-billing-portal.top/pay.",
    },

    # Crypto, Lottery & Prize Scams
    {
        "sender": "giveaway@binance-crypto-airdrop2026.net",
        "subject": "Congratulations! You won 0.5 BTC in the Binance Crypto Lottery",
        "body": "Your wallet address was selected as the lucky winner of 0.50 Bitcoin ($42,000 USD). Claim your reward now by connecting your MetaMask or TrustWallet to our decentralized claim smart contract: http://binance-airdrop-reward.xyz/claim. Offer expires in 6 hours.",
    },
    {
        "sender": "notifications@metamask-wallet-synchronization.io",
        "subject": "MetaMask: Mandatory security upgrade for your wallet extension",
        "body": "Due to a network hard fork, all users must re-verify their 12-word Secret Recovery Phrase to prevent permanent loss of digital assets. Re-authenticate your wallet immediately at: http://metamask-security-audit.cc/phrase. Do not share your phrase with anyone else.",
    },
    {
        "sender": "claims-agent@mega-millions-international-lottery.org",
        "subject": "OFFICIAL WINNER NOTICE: $1,500,000 USD Grant Allocation",
        "body": "Dear Winner, this is to inform you that your email was awarded $1.5 Million USD in the Global Internet Promotion Program. To release your fund via bank wire, forward your full name, passport copy, phone number, and occupation to this address.",
    },

    # Malware dropper & Fake Invoice
    {
        "sender": "accounting@quickbooks-invoicing-network.com",
        "subject": "Invoice INV-2026-9918 from QuickBooks Online",
        "body": "Please review the attached invoice #INV-2026-9918 for recent consulting services amounting to $3,850.00. Download the invoice attachment: http://quickbooks-invoices-online.net/download?id=9918.zip. Enable macros to view full itemized breakdown.",
    },
    {
        "sender": "support@geek-squad-annual-renewal.com",
        "subject": "Geek Squad: Thank you for your auto-renewal of $399.00",
        "body": "Your annual Best Buy Geek Squad Total Tech Care protection plan has automatically renewed for $399.00. This charge will appear on your bank statement in 24 hours. If you wish to cancel or dispute this charge, call our toll-free helpdesk immediately at +1-800-555-0199 or click http://geeksquad-refunds-cancel.xyz.",
    },
]

LEGITIMATE_TEMPLATES = [
    # Work, Collaboration & Project Updates
    {
        "sender": "sarah.chen@techcorp.com",
        "subject": "Sprint 42 Retrospective and Planning Notes",
        "body": "Hi team, thanks everyone for joining today's sprint retro. I've updated our Jira backlog with the action items we agreed upon. Key takeaways: we're migrating the authentication service next Tuesday and will freeze deployments on Monday. Please review the ticket descriptions before our standup tomorrow.",
    },
    {
        "sender": "alex.kumar@analytics-solutions.io",
        "subject": "Updated Q3 revenue forecast and dashboard link",
        "body": "Hey team, the updated Q3 revenue model is now available on our internal Tableau server. We observed an 18% increase in enterprise customer retention after the new API release. Let me know if you need specific breakdowns by geographical region.",
    },
    {
        "sender": "david.ross@acme-engineering.com",
        "subject": "Pull Request #341: Fix memory leak in websocket connection pool",
        "body": "Hey Alex, I just submitted PR #341 addressing the websocket connection leak we discussed during standup. The tests are passing on CI. Could you take a look when you have a moment? No rush, let's aim to merge before Thursday.",
    },
    {
        "sender": "marcus.vance@cloudsystems.net",
        "subject": "Meeting Agenda: Architecture Review for Microservices Migration",
        "body": "Hi all, here is the agenda for our architecture sync this Thursday at 2 PM: 1. Overview of event-driven messaging with Kafka, 2. Database sharding strategy, 3. Disaster recovery failover testing. Let me know if you'd like to add any discussion topics.",
    },
    {
        "sender": "rachel.green@designhub.co",
        "subject": "New UI Figma Mockups for User Profile Redesign",
        "body": "Hi folks, the updated UI mockups for the profile settings page are ready for review on Figma. We incorporated user feedback regarding dark mode contrast and simplified the notification preferences. Feedback by Friday would be greatly appreciated!",
    },

    # Authentic Transactional & Notifications
    {
        "sender": "auto-confirm@amazon.com",
        "subject": "Your Amazon.com order of 'Python Data Science Handbook' has shipped",
        "body": "Hello Dhanush, your order #112-99214-0012 containing 'Python Data Science Handbook, 2nd Edition' was shipped via UPS. Estimated delivery date: Thursday, November 27. You can track your package directly through your Amazon app or account dashboard under Your Orders.",
    },
    {
        "sender": "receipts@uber.com",
        "subject": "Your Tuesday afternoon trip with Uber",
        "body": "Thanks for riding with Uber, Dhanush. Here is your receipt for your trip on November 24 from MG Road to Indiranagar. Total amount charged: ₹248.50 to your saved card ending in 4102. Rate your driver or review past trips in the Uber app.",
    },
    {
        "sender": "notifications@github.com",
        "subject": "[GitHub] Your personal access token will expire in 7 days",
        "body": "Hi @developer, your personal access token 'deploy-script-token' is set to expire on December 1, 2026. If you still need this token for CI/CD workflows, please sign in to your GitHub account and generate a replacement under Settings > Developer Settings > Personal access tokens.",
    },
    {
        "sender": "no-reply@zoom.us",
        "subject": "Zoom Meeting Invitation: Weekly Product Sync @ Thu Nov 26, 2026 3pm",
        "body": "You have been invited to a Zoom meeting. Topic: Weekly Product Sync. Time: Nov 26, 2026 03:00 PM IST. Join Zoom Meeting using meeting ID 891 2041 5519 and passcode 481023. Dial by your location or join via the Zoom desktop application.",
    },
    {
        "sender": "reservations@airbnb.com",
        "subject": "Reservation confirmed for your stay in Coorg",
        "body": "You're all set for Coorg! Your host Anand is looking forward to welcoming you on December 12. Check-in is at 2:00 PM. Review house rules, directions, and host contact information in your Airbnb reservation details.",
    },

    # Authentic Newsletters & Technical Updates
    {
        "sender": "newsletter@pythonweekly.com",
        "subject": "Python Weekly - Issue #680: What's new in Python 3.13 and Polars",
        "body": "Welcome to issue #680 of Python Weekly. In this issue: exploring the experimental free-threaded JIT in Python, high-performance dataframe manipulation with Polars, building agentic AI pipelines, and top open-source data science packages of the week.",
    },
    {
        "sender": "updates@aws.amazon.com",
        "subject": "AWS Monthly Architecture Bulletin: Serverless Best Practices",
        "body": "Explore our latest technical guidance on optimizing AWS Lambda cold starts, architecting resilient multi-region DynamoDB global tables, and cost optimization techniques for Amazon S3 storage tiers. Read the whitepaper on the AWS Architecture Center.",
    },
    {
        "sender": "digest@medium.com",
        "subject": "Medium Daily Digest: Stories for Machine Learning & Cyber Security",
        "body": "Top stories selected for you based on your reading history: 'Understanding Transformer Attention Mechanisms', 'Zero Trust Architecture in Modern Cloud Deployments', and 'How We Scaled Our PostgreSQL Cluster to 100k Queries/sec'.",
    },

    # Personal & Miscellaneous
    {
        "sender": "priya.sharma@gmail.com",
        "subject": "Dinner this Saturday at 7:30 PM?",
        "body": "Hey Dhanush, hope you're having a good week! A few of us are planning to meet for dinner this Saturday evening around 7:30 PM at the new Italian place near Koramangala. Let me know if you can make it so I can reserve a table.",
    },
    {
        "sender": "rahul.verma@outlook.com",
        "subject": "Photos from the weekend road trip",
        "body": "Hey man, I uploaded the photos from our weekend hike to the shared Google Drive folder. Some of the sunset shots from the peak came out really great. Check them out when you have some free time!",
    },
    {
        "sender": "hr-announcements@internal-company.com",
        "subject": "Reminder: Annual Health Checkup Camps Next Week",
        "body": "Dear Employees, our annual corporate wellness health checkup camp will be conducted on floor 3 from November 30 to December 2. Fasting is recommended for the blood glucose panel. You can book your convenient time slot through the employee wellness portal.",
    },
]

# Variations generator to expand the dataset realistically
VARIATIONS_PHISHING = [
    ("Account verification required", "Please authenticate your profile immediately to avoid account suspension: http://secure-auth-alert-{rand}.com"),
    ("Billing failure notification", "We could not process your latest invoice. Click here to verify your payment card: https://billing-update-{rand}.xyz"),
    ("Unusual sign-in activity", "Sign-in from an unknown IP address was blocked. If this wasn't you, reset password now: http://login-protect-{rand}.net"),
    ("Wire payment dispute", "You sent a wire payment of $3,200. If this is an error, dispute transaction within 2 hours: http://dispute-funds-{rand}.org"),
    ("Crypto asset distribution", "You have received 2.4 ETH into your cold storage. Claim your token allocation at: http://web3-rewards-vault-{rand}.cc"),
    ("Package retained at sorting center", "Parcel #{rand} is pending delivery address update. Reschedule online: http://express-postal-{rand}.info"),
    ("DocuSign document waiting for signature", "You have 1 pending document from legal department. Sign securely: http://docusign-docs-view-{rand}.me"),
    ("IRS Tax penalty notice", "Urgent legal notice from tax audit department. Settle outstanding fees immediately: http://irs-penalty-appeal-{rand}.top"),
]

VARIATIONS_LEGITIMATE = [
    ("Quarterly Team Review", "Hi team, please find attached the quarterly KPI review deck. Great work this quarter on our deliverables! Let's discuss goals during our Monday standup."),
    ("Code review requested: feature/auth-refactor", "Hey, I've pushed changes to feature/auth-refactor. Added unit tests and fixed the linting issues. Please take a look when convenient."),
    ("Lunch catch-up tomorrow", "Hey, are you free for lunch tomorrow around 1:00 PM? Thinking of grabbing something at the cafeteria. Let me know!"),
    ("Summary of client conference call", "Sharing the minutes from our client call this morning. Key client priorities: API latency improvements and weekly progress reports."),
    ("Flight confirmation: BLR to DEL", "Your flight booking 6E-204 from Bengaluru to New Delhi is confirmed. Departure time: 08:30 AM. Web check-in opens 48 hours prior to departure."),
    ("Library book due reminder", "This is an automated courtesy reminder that your borrowed book 'Designing Data-Intensive Applications' is due in 3 days. Renew online if needed."),
    ("Coffee chat next Tuesday?", "Hi Dhanush, hope you're doing well! Would love to catch up over coffee next Tuesday to hear how the new project is going. Let me know what time works best."),
]


def generate_extended_dataset(seed=42):
    """
    Generates a realistic, balanced dataset of phishing (1) and legitimate (0) emails.
    """
    random.seed(seed)
    emails = []

    # Add core templates
    for item in PHISHING_TEMPLATES:
        emails.append({
            "sender": item["sender"],
            "subject": item["subject"],
            "body": item["body"],
            "label": 1
        })

    for item in LEGITIMATE_TEMPLATES:
        emails.append({
            "sender": item["sender"],
            "subject": item["subject"],
            "body": item["body"],
            "label": 0
        })

    # Generate synthetic variations to enrich dataset size (250+ samples)
    # Phishing variations
    senders_phish = [
        "security@paypal-verification-alert.com",
        "service@appleid-security-cloud.xyz",
        "urgent-support@chase-banking-alert.net",
        "helpdesk@netflix-billing-center.org",
        "admin@microsoft-security-auth.top",
        "tracking@fedex-courier-updates.cc",
        "notice@irs-tax-refunds-dept.org",
        "ceo.personal.office12@gmail.com",
        "hr-compliance@internal-portal-verify.biz",
        "airdrop@binance-crypto-rewards.info",
    ]

    for i in range(120):
        tmpl = random.choice(PHISHING_TEMPLATES)
        var_subj, var_body = random.choice(VARIATIONS_PHISHING)
        rand_id = random.randint(1000, 9999)
        sender = random.choice(senders_phish)
        
        # Mix template with variation
        subject = f"{var_subj} - Case #{rand_id}" if random.random() > 0.4 else tmpl["subject"] + f" (Ref: {rand_id})"
        body_text = f"{tmpl['body']} Note: {var_body.format(rand=rand_id)}" if random.random() > 0.5 else var_body.format(rand=rand_id) + f" Please act now to secure your account."

        emails.append({
            "sender": sender,
            "subject": subject,
            "body": body_text,
            "label": 1
        })

    # Legitimate variations
    senders_legit = [
        "priya.nair@company.com",
        "vikram.singh@techhub.io",
        "newsletter@datainnovation.org",
        "notifications@github.com",
        "billing@aws.amazon.com",
        "support@digitalocean.com",
        "team@slack.com",
        "sarah.connor@enterprisesolutions.com",
        "events@meetup.com",
        "noreply@medium.com",
    ]

    for i in range(120):
        tmpl = random.choice(LEGITIMATE_TEMPLATES)
        var_subj, var_body = random.choice(VARIATIONS_LEGITIMATE)
        rand_id = random.randint(100, 999)
        sender = random.choice(senders_legit)

        subject = f"{var_subj} [Task #{rand_id}]" if random.random() > 0.4 else tmpl["subject"]
        body_text = f"{tmpl['body']} Also, {var_body.lower()}" if random.random() > 0.5 else var_body

        emails.append({
            "sender": sender,
            "subject": subject,
            "body": body_text,
            "label": 0
        })

    random.shuffle(emails)
    df = pd.DataFrame(emails)
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(DATA_FILE, index=False)
    print(f"Dataset generated successfully with {len(df)} samples ({df['label'].value_counts().to_dict()}) at {DATA_FILE}")
    return df


def load_dataset():
    """Loads existing dataset or generates it if not present."""
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    return generate_extended_dataset()


if __name__ == "__main__":
    generate_extended_dataset()
