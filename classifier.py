import os
import json
import re
import pandas as pd
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


FAKE_REPLIES = [
    "Yes, this sounds interesting. Please send me more details.",
    "Not interested at this time, thank you.",
    "",
    "Can we schedule a quick call next week?",
    "Please remove me from your list.",
]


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
                "content": "You classify sales email replies. Return only valid JSON.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.1,
    )

    content = response.choices[0].message.content
    return extract_json(content)


def classify_reply(reply_text):
    prompt = f"""
Classify this sales email reply as exactly one of:
- Interested
- Not Interested
- No Reply

Reply:
"{reply_text}"

Rules:
- If the reply asks for details or a call, classify as Interested
- If the reply says no, remove me, or not interested, classify as Not Interested
- If the reply is empty, classify as No Reply

Return JSON only in this exact format:
{{
  "response_class": "Interested"
}}
"""

    result = ask_groq_json(prompt)
    return result.get("response_class", "No Reply")


def classify_responses(csv_path="leads.csv"):
    df = pd.read_csv(csv_path)

    response_classes = []
    reply_texts = []

    for index, row in df.iterrows():
        fake_reply = FAKE_REPLIES[index % len(FAKE_REPLIES)]

        print(f"Classifying reply for lead {index + 1}: {row['name']} - {row['company']}")

        try:
            response_class = classify_reply(fake_reply)
        except Exception as error:
            response_class = f"Classification failed: {error}"

        reply_texts.append(fake_reply)
        response_classes.append(response_class)

    df["reply_text"] = reply_texts
    df["response_class"] = response_classes

    df.to_csv(csv_path, index=False)

    print("Response classification completed and saved to leads.csv")
    return df


if __name__ == "__main__":
    classify_responses()