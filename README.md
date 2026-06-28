# AI-Powered Sales Campaign CRM

## Overview

This project is a Python-based AI sales campaign CRM pipeline. It reads leads from a CSV file, uses Groq LLM to score leads, creates buyer personas, drafts personalized outreach emails, sends emails locally using MailHog, classifies sample responses, and generates a campaign summary report.

## Tech Stack

- Python
- pandas
- Groq API
- MailHog
- smtplib
- python-dotenv
- Docker

## Project Structure

```text
project/
├── leads.csv
├── main.py
├── scorer.py
├── enricher.py
├── mailer.py
├── classifier.py
├── reporter.py
├── reports/
├── .env
├── .env.example
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md