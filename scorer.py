import os
import json
import re
import pandas as pd
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def extract_json(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON found in AI response")
    return json.loads(match.group())


def ask_groq_json(prompt):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": "You are a sales CRM assistant. Return only valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content
    return extract_json(content)


def score_single_lead(row):
    prompt = f"""
You are scoring a sales lead for an AI-powered CRM campaign.

Lead details:
Name: {row['name']}
Company: {row['company']}
Role: {row['role']}
Email: {row['email']}
Industry: {row['industry']}

Score this lead from 1 to 10.
Use this logic:
- Higher score if the role is decision-maker or manager level
- Higher score if the industry may need CRM, automation, analytics, or sales outreach
- Lower score if the role looks less relevant

Return JSON only in this exact format:
{{
  "priority": 8,
  "score_reason": "Short reason in one sentence"
}}
"""

    result = ask_groq_json(prompt)

    priority = result.get("priority", 5)
    reason = result.get("score_reason", "No reason provided")

    return priority, reason


def score_leads(csv_path="leads.csv"):
    df = pd.read_csv(csv_path)

    priorities = []
    score_reasons = []

    for index, row in df.iterrows():
        print(f"Scoring lead {index + 1}: {row['name']} - {row['company']}")

        try:
            priority, reason = score_single_lead(row)
        except Exception as error:
            priority = 5
            reason = f"Scoring failed: {error}"

        priorities.append(priority)
        score_reasons.append(reason)

    df["priority"] = priorities
    df["score_reason"] = score_reasons

    df.to_csv(csv_path, index=False)

    print("Lead scoring completed and saved to leads.csv")
    return df


if __name__ == "__main__":
    score_leads()