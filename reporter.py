import os
import pandas as pd
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def ask_groq_text(prompt):
    """
    Sends campaign stats to Groq and gets a short summary paragraph.
    """
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a marketing campaign analyst. Write short, clear campaign summaries.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
    )

    return response.choices[0].message.content


def generate_report(csv_path="leads.csv", report_path="reports/campaign_summary.md"):
    """
    Reads enriched leads.csv, calculates stats, and creates a markdown report.
    """
    df = pd.read_csv(csv_path)

    total_leads = len(df)

    if "email_sent" in df.columns:
        emails_sent = int((df["email_sent"] == True).sum())
    else:
        emails_sent = 0

    if "response_class" in df.columns:
        interested = int((df["response_class"] == "Interested").sum())
        not_interested = int((df["response_class"] == "Not Interested").sum())
        no_reply = int((df["response_class"] == "No Reply").sum())
    else:
        interested = 0
        not_interested = 0
        no_reply = 0

    prompt = f"""
Create a short campaign summary paragraph using these stats:

Total leads: {total_leads}
Emails sent: {emails_sent}
Interested: {interested}
Not Interested: {not_interested}
No Reply: {no_reply}

Keep it professional and simple.
"""

    try:
        ai_summary = ask_groq_text(prompt)
    except Exception as error:
        ai_summary = f"AI summary generation failed: {error}"

    report_content = f"""# AI Sales Campaign Summary

## Campaign Stats

- Total leads: {total_leads}
- Emails sent: {emails_sent}
- Interested: {interested}
- Not Interested: {not_interested}
- No Reply: {no_reply}

## AI Summary

{ai_summary}
"""

    os.makedirs("reports", exist_ok=True)

    with open(report_path, "w", encoding="utf-8") as file:
        file.write(report_content)

    print(f"Campaign report generated: {report_path}")

    return report_content


if __name__ == "__main__":
    generate_report()