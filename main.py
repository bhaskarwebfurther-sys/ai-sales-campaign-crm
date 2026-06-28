from scorer import score_leads
from enricher import enrich_personas
from mailer import send_emails
from classifier import classify_responses


def main():
    print("Starting AI-Powered Sales Campaign CRM")

    print("Step 1: Scoring leads")
    score_leads()

    print("Step 2: Creating buyer personas")
    enrich_personas()

    print("Step 3: Drafting and sending emails")
    send_emails()

    print("Step 4: Classifying responses")
    classify_responses()

    print("Day 5 completed successfully")


if __name__ == "__main__":
    main()