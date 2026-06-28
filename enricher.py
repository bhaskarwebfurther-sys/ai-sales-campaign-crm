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
                "content": "You are a CRM buyer persona assistant. Return only valid JSON."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
    )

    content = response.choices[0].message.content
    return extract_json(content)


def create_persona(row):
    prompt = f"""
Create a short buyer persona for this sales lead.

Lead details:
Name: {row['name']}
Company: {row['company']}
Role: {row['role']}
Industry: {row['industry']}
Priority Score: {row.get('priority', 'N/A')}

The persona should be 3 to 5 words.

Examples:
- Growth-Focused Founder
- Cost-Conscious Ops Manager
- Data-Driven Marketing Lead
- Tech-Savvy IT Leader
- Compliance-Focused Banking Manager

Return JSON only in this exact format:
{{
  "persona": "Growth-Focused Founder"
}}
"""

    result = ask_groq_json(prompt)
    return result.get("persona", "General Business Buyer")


def enrich_personas(csv_path="leads.csv"):
    df = pd.read_csv(csv_path)

    personas = []

    for index, row in df.iterrows():
        print(f"Creating persona for lead {index + 1}: {row['name']} - {row['company']}")

        try:
            persona = create_persona(row)
        except Exception as error:
            persona = f"Persona failed: {error}"

        personas.append(persona)

    df["persona"] = personas
    df.to_csv(csv_path, index=False)

    print("Buyer persona enrichment completed and saved to leads.csv")
    return df


if __name__ == "__main__":
    enrich_personas()