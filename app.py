import os
import json
import smtplib
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import streamlit as st
import gspread
from dotenv import load_dotenv
from openai import OpenAI
from google.oauth2.service_account import Credentials

load_dotenv()

st.set_page_config(page_title="AI Customer Onboarding", page_icon="🤖", layout="centered")
st.title("🤖 AI Customer Onboarding Agent")
st.write("Intelligent customer profiling and onboarding system")

required_env = ["OPENAI_API_KEY", "GOOGLE_SHEET_ID", "SENDER_EMAIL", "GMAIL_APP_PASSWORD"]
missing = [key for key in required_env if not os.getenv(key)]
if missing:
    st.error("Missing environment variables: " + ", ".join(missing) + ". Add them to your .env file.")
    st.stop()

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
SERVICE_ACCOUNT_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE", "google_service_account.json")
SPREADSHEET_ID = os.environ["GOOGLE_SHEET_ID"]

@st.cache_resource
def connect_google_sheets():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)
    return gspread.authorize(credentials).open_by_key(SPREADSHEET_ID).sheet1

try:
    worksheet = connect_google_sheets()
except Exception as exc:
    st.error(f"Google Sheets connection failed: {exc}")
    st.stop()

def generate_customer_profile(customer):
    prompt = f"""
    You are an AI customer onboarding assistant.
    Customer name: {customer['name']}
    Email: {customer['email']}
    Location: {customer['location']}
    Interests: {customer['interests']}

    Return valid JSON with exactly these keys:
    profile, interest, welcome_email, final_review.
    Create a professional customer profile, relevant interest analysis,
    personalized welcome email, and concise quality review.
    Do not invent missing information, discounts, or promises.
    """
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    result = json.loads(response.choices[0].message.content)
    required = ["profile", "interest", "welcome_email", "final_review"]
    if not all(key in result for key in required):
        raise ValueError("The AI response did not contain all required fields.")
    return result

def save_customer_to_sheets(customer, result):
    headers = [
        "Date", "Customer Name", "Email", "Location", "Interests",
        "Customer Profile", "Interest Analysis", "Welcome Email", "Quality Review",
    ]
    rows = worksheet.get_all_values()
    if not rows:
        worksheet.update(range_name="A1:I1", values=[headers])
        rows = [headers]

    email = customer["email"].strip().lower()
    existing = [row[2].strip().lower() for row in rows[1:] if len(row) > 2 and row[2].strip()]
    if email in existing:
        return False, "Customer already exists in Google Sheets."

    row = [
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        customer["name"], email, customer["location"], customer["interests"],
        result["profile"], result["interest"], result["welcome_email"], result["final_review"],
    ]
    worksheet.append_row(row, value_input_option="RAW")
    return True, "Customer saved successfully!"

def send_welcome_email(customer, welcome_text):
    sender = os.environ["SENDER_EMAIL"]
    app_password = os.environ["GMAIL_APP_PASSWORD"]
    message = MIMEMultipart()
    message["From"] = sender
    message["To"] = customer["email"]
    message["Subject"] = f"Welcome {customer['name']}!"
    message.attach(MIMEText(welcome_text, "plain", "utf-8"))

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(sender, app_password)
        server.send_message(message)
    return "Welcome email sent successfully!"

st.divider()
st.subheader("📝 Customer Registration")
with st.form("customer_form"):
    name = st.text_input("Customer Name")
    email = st.text_input("Customer Email")
    location = st.text_input("Customer Location")
    interests = st.text_area("Customer Interests")
    submitted = st.form_submit_button("Generate AI Customer Profile")

if submitted:
    if not all([name.strip(), email.strip(), location.strip(), interests.strip()]):
        st.warning("Please fill in all customer details.")
    elif "@" not in email or "." not in email.split("@")[-1]:
        st.warning("Please enter a valid email address.")
    else:
        customer = {
            "name": name.strip(),
            "email": email.strip(),
            "location": location.strip(),
            "interests": interests.strip(),
        }
        try:
            with st.spinner("AI is analysing customer information..."):
                result = generate_customer_profile(customer)
            st.session_state["customer"] = customer
            st.session_state["result"] = result
            st.session_state["saved"] = False
            st.session_state["email_sent"] = False
            st.success("AI customer profile generated successfully!")
        except Exception as exc:
            st.error(f"AI generation failed: {exc}")

if "result" in st.session_state:
    customer = st.session_state["customer"]
    result = st.session_state["result"]
    st.divider()
    st.subheader("📊 AI Generated Customer Profile")
    st.write("**Customer Name**")
    st.write(customer["name"])
    st.write("**Customer Profile**")
    st.write(result["profile"])
    st.write("**Interest Analysis**")
    st.write(result["interest"])
    st.write("**Personalized Welcome Email**")
    st.text_area("Email Preview", value=result["welcome_email"], height=220, disabled=True)
    st.write("**Quality Review**")
    st.write(result["final_review"])

    st.divider()
    st.subheader("📊 Save Customer Information")
    if st.button("Save Customer to Google Sheets", disabled=st.session_state.get("saved", False)):
        try:
            saved, message = save_customer_to_sheets(customer, result)
            if saved:
                st.session_state["saved"] = True
                st.success(message)
            else:
                st.warning(message)
        except Exception as exc:
            st.error(f"Google Sheets error: {exc}")

    st.divider()
    st.subheader("📧 Send Welcome Email")
    st.write(f"Recipient: {customer['email']}")
    if st.button("Send Welcome Email", disabled=st.session_state.get("email_sent", False)):
        try:
            with st.spinner("Sending welcome email..."):
                message = send_welcome_email(customer, result["welcome_email"])
            st.session_state["email_sent"] = True
            st.success(message)
        except Exception as exc:
            st.error(f"Email sending failed: {exc}")

st.divider()
st.caption("AI Customer Onboarding Agent | Powered by OpenAI, Google Sheets, Streamlit and Gmail")
