# AI Customer Onboarding Agent

An AI-powered customer onboarding workflow built with **Python, Streamlit, OpenAI, Google Sheets and Gmail**.

The application collects customer details, generates a personalized customer profile and interest analysis, drafts a welcome email, reviews the email content, stores the onboarding record in Google Sheets, and sends the welcome email through Gmail.

## Workflow

```text
Customer Registration (Streamlit)
            |
            v
   OpenAI Customer Profiling
            |
            v
      Interest Analysis
            |
            v
 Personalized Welcome Email
            |
            v
        Quality Review
          /       \
         v         v
 Google Sheets    Gmail
  Save Record   Send Email
```

## Features

- Customer registration: name, email, location and interests.
- AI-generated customer profile using OpenAI `gpt-4.1-mini`.
- Interest analysis to support personalized onboarding.
- Personalized welcome email generation.
- AI quality review of the generated email.
- Save customer details and AI outputs to Google Sheets.
- Send the welcome email using Gmail SMTP.
- Duplicate-email check before adding a customer record.

## Technology stack

Python · Streamlit · OpenAI API · Google Sheets API · gspread · Gmail SMTP · Jupyter Notebook

## Project structure

- `app.py` — Streamlit application.
- `customer_onboarding_agents.ipynb` — notebook demonstrating the agent workflow.
- `requirements.txt` — Python dependencies.
- `.env.example` — template for required environment variables.
- `.gitignore` — excludes secrets and local files.

## Setup

1. Clone this repository:

   ```bash
   git clone https://github.com/AkshayaSamraj/AI-Customer-Onboarding-Agent.git
   cd AI-Customer-Onboarding-Agent
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv venv
   ```

   Windows: `venv\\Scripts\\activate`

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and provide your own credentials:

   - `OPENAI_API_KEY` — OpenAI API key.
   - `SENDER_EMAIL` — Gmail sender address.
   - `GMAIL_APP_PASSWORD` — Gmail App Password, not your normal password.
   - `GOOGLE_SERVICE_ACCOUNT_FILE` — path to your Google service-account JSON file.
   - `GOOGLE_SHEET_ID` — Google spreadsheet ID.

5. Share the Google Sheet with the service-account email and grant Editor access.

6. Run the app:

   ```bash
   streamlit run app.py
   ```

## How to use

1. Enter customer name, email, location and interests.
2. Generate the AI customer profile.
3. Review the profile, interest analysis, welcome email and quality review.
4. Save the customer record to Google Sheets.
5. Send the personalized welcome email.

## Security and privacy

Never commit API keys, Gmail App Passwords, Google service-account JSON files, or real customer records. Use environment variables or Streamlit secrets. Use synthetic customer details in public demonstrations. The sample spreadsheet and screenshots should be kept private or redacted before sharing.

## Learning outcomes

This project demonstrates LLM integration, structured prompting, AI-generated content review, Python API integration, spreadsheet automation and email automation.

## Author

**Akshaya Samraj**  
GenAI | Python | Streamlit | OpenAI API | Automation
