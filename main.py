from scorer import score_leads
from enricher import enrich_personas


def main():
    print("Starting AI-Powered Sales Campaign CRM")

    print("Step 1: Scoring leads")
    score_leads()

    print("Step 2: Creating buyer personas")
    enrich_personas()

    print("Day 3 completed successfully")


if __name__ == "__main__":
    main()