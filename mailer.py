import os
import json
import re
import smtplib
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_json(text):
    """
    Extract JSON from Groq response.
    Sometimes AI may return extra text, so this safely finds the JSON object.
    """
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON found in AI response")
    return json.loads(match.group())


def ask_groq_json(prompt):
    """
    Send prompt to Groq and return JSON response.
    """
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a professional sales email writer. Return only valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4,
    )

    content = response.choices[0].message.content
    return extract_json(content)


def draft_email(row):
    """
    Ask Groq to draft a personalized cold email for one lead.
    """
    prompt = f"""
Write a short personalized cold outreach email for this sales lead.

Lead details:
Name: {row['name']}
Company: {row['company']}
Role: {row['role']}
Industry: {row['industry']}
Persona: {row.get('persona', 'Business Buyer')}
Priority Score: {row.get('priority', 'N/A')}

Rules:
- Email must be 3 to 4 lines only
- Keep it professional
- Mention the lead's company or role
- End with a simple call-to-action
- Do not use pushy language

Return JSON only in this exact format:
{{
  "subject": "Short subject line",
  "body": "Email body here"
}}
"""

    return ask_groq_json(prompt)


def send_to_mailhog(to_email, subject, body):
    """
    Send email to MailHog local SMTP server.
    MailHog catches the email locally; it does not send real emails.
    """
    sender_email = "sales@demo-crm.com"

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = to_email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    smtp_host = os.getenv("SMTP_HOST", "localhost")
    smtp_port = int(os.getenv("SMTP_PORT", "1025"))

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.sendmail(sender_email, to_email, message.as_string())


def send_emails(csv_path="leads.csv"):
    """
    Read leads.csv, draft emails using Groq,
    send them to MailHog, and update the CSV.
    """
    df = pd.read_csv(csv_path)

    sent_status = []
    email_subjects = []
    email_bodies = []

    for index, row in df.iterrows():
        print(f"Drafting and sending email for lead {index + 1}: {row['name']} - {row['company']}")

        try:
            email = draft_email(row)

            subject = email.get("subject", "Quick question")
            body = email.get("body", "")

            send_to_mailhog(row["email"], subject, body)

            sent_status.append(True)
            email_subjects.append(subject)
            email_bodies.append(body)

        except Exception as error:
            sent_status.append(False)
            email_subjects.append("")
            email_bodies.append(f"Email failed: {error}")

    df["email_subject"] = email_subjects
    df["email_body"] = email_bodies
    df["email_sent"] = sent_status

    df.to_csv(csv_path, index=False)

    print("Emails drafted and sent to MailHog. Results saved to leads.csv")
    return df


if __name__ == "__main__":
    send_emails()