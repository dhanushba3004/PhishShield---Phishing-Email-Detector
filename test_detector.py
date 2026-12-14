"""
End-to-end verification script for Phishing Email Detector.
Tests known phishing attacks and authentic communications.
"""

from model import predict_email

test_cases = [
    {
        "name": "PayPal Suspension Phish",
        "sender": "service-security@paypa1-update.xyz",
        "subject": "URGENT: Your account has been suspended - action required immediately",
        "body": "Dear customer, we detected an unauthorized login. Please confirm your password and card details at http://paypa1-security-verify.xyz/login within 24 hours to prevent account freeze.",
        "expected": "Phishing Email"
    },
    {
        "name": "CEO Wire Fraud",
        "sender": "ceo.urgent.confidential@gmail.com",
        "subject": "Urgent request: are you at your desk?",
        "body": "Hi, I need you to purchase 5 Apple Gift Cards worth $200 each for our clients. Send me the claim codes right away. Keep this strictly confidential.",
        "expected": "Phishing Email"
    },
    {
        "name": "Sprint Retrospective (Legitimate)",
        "sender": "sarah.chen@techcorp.com",
        "subject": "Sprint 42 Retrospective and Planning Notes",
        "body": "Hi team, thanks everyone for joining today's sprint retro. I've updated our Jira backlog with the action items we agreed upon. Let's discuss tomorrow during our standup.",
        "expected": "Legitimate Email"
    },
    {
        "name": "Amazon Order Delivery (Legitimate)",
        "sender": "auto-confirm@amazon.com",
        "subject": "Your Amazon.com order has shipped",
        "body": "Hello Dhanush, your order containing the requested books has shipped via UPS. You can track your package directly through the Amazon app under Your Orders.",
        "expected": "Legitimate Email"
    }
]

def run_tests():
    print("=" * 65)
    print("RUNNING END-TO-END PHISHING DETECTOR TESTS")
    print("=" * 65)

    all_passed = True
    for tc in test_cases:
        res = predict_email(tc["sender"], tc["subject"], tc["body"])
        verdict = res["verdict"]
        score = res["final_score"]
        status = "PASSED" if verdict == tc["expected"] else "FAILED"
        if status == "FAILED":
            all_passed = False

        print(f"\n[{status}] Test: {tc['name']}")
        print(f"  • Expected: {tc['expected']}")
        print(f"  • Predicted: {verdict} ({res['risk_level']}) - Threat Score: {score}%")
        print(f"  • NLP Score: {res['nlp_score']}%, Heuristic Score: {res['heuristic_score']}%")
        if res["warnings"]:
            print(f"  • Red Flags: {len(res['warnings'])} warnings detected")
            for w in res["warnings"][:2]:
                print(f"    - {w}")

    print("\n" + "=" * 65)
    if all_passed:
        print("ALL TESTS PASSED SUCCESSFULLY! 🚀")
    else:
        print("SOME TESTS FAILED.")
    print("=" * 65)

if __name__ == "__main__":
    run_tests()
