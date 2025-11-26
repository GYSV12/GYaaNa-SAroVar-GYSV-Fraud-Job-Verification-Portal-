import streamlit as st
import re
from html import escape
import pandas as pd
import webbrowser

st.set_page_config(page_title="GYSV — Advanced Job & Regex Tool", layout="wide")

st.title("GYaaNa SAroVar (GYSV) — Fraud & Job Verification Portal")

# Sidebar Navigation
page = st.sidebar.radio("Select Tool", ["Home", "Regex Matcher", "Email Validator", "Fake Job Detector"])

# --------------------------
# HOME PAGE
# --------------------------
if page == "Home":
    st.header("Welcome to GYSV Tool Hub")
    st.write("Choose any tool from the sidebar to start analyzing regex patterns or job postings.")
    st.markdown("""
    **Available Tools:**  
    - 🔎 Regex Matcher  
    - 📧 Email Validator  
    - 🚨 Fake Job & Fraud Detector
    """)

# --------------------------
# REGEX MATCHER
# --------------------------
elif page == "Regex Matcher":
    st.header("🔎 Regex Matcher Tool")

    test_string = st.text_area("Enter Test String", height=150)
    regex_pattern = st.text_input("Enter Regex Pattern")

    if st.button("Find Matches"):
        try:
            matches = re.findall(regex_pattern, test_string)
            if matches:
                st.success(f"Matches Found: {len(matches)}")
                # Highlight matches in original text
                highlighted = escape(test_string)
                for m in matches:
                    highlighted = re.sub(re.escape(m), f"<mark>{m}</mark>", highlighted)
                st.markdown(f"<p style='font-family:monospace'>{highlighted}</p>", unsafe_allow_html=True)
            else:
                st.info("No matches found.")
        except re.error:
            st.error("❌ Invalid Regex Pattern")

# --------------------------
# EMAIL VALIDATOR
# --------------------------
elif page == "Email Validator":
    st.header("📧 Email Validator")

    email = st.text_input("Enter Email")
    if st.button("Validate Email"):
        email_regex = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
        if re.match(email_regex, email):
            st.success(f"✔️ {email} is valid.")
        else:
            st.error(f"❌ {email} is invalid.")

# --------------------------
# FAKE JOB DETECTOR
# --------------------------
elif page == "Fake Job Detector":
    st.header("🚨 Advanced Fake Job & Fraud Detector")

    company_name = st.text_input("Company Name")
    job_description = st.text_area("Job Posting / Description / Address", height=200)

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔍 Google Search"):
            webbrowser.open(f"https://www.google.com/search?q={company_name}+company+review")
    with col2:
        if st.button("🔍 LinkedIn Search"):
            webbrowser.open(f"https://www.linkedin.com/search/results/all/?keywords={company_name}")
    with col3:
        if st.button("🔍 Naukri Search"):
            webbrowser.open(f"https://www.naukri.com/{company_name.replace(' ', '-')}-jobs")

    if st.button("Check Fraud"):
        fraud_keywords = [
            "pay", "payment", "registration fee", "consultancy",
            "security deposit", "training fee", "whatsapp only",
            "offer letter fee", "advance payment",
            "part time data entry", "sms typing job",
            "refund after joining", "bond amount",
            "no interview", "direct joining",
            "lottery", "winner", "urgent", "free",
            "money", "investment"
        ]

        email_fraud_domains = [
            "@gmail.com", "@yahoo.com", "@outlook.com"
        ]

        name_lower = company_name.lower()
        desc_lower = job_description.lower()

        # Detect fraud keywords
        detected_keywords = [k for k in fraud_keywords if k.lower() in desc_lower]
        detected_emails = [k for k in email_fraud_domains if k in desc_lower]

        fraud_score = min(len(detected_keywords + detected_emails) * 10, 100)

        # Verdict
        if fraud_score >= 60:
            verdict = "⚠️ High Risk — Likely Fraudulent"
            color = "red"
        elif fraud_score >= 30:
            verdict = "⚠️ Medium Risk — Check Carefully"
            color = "orange"
        else:
            verdict = "✔️ Low Risk — Likely Safe"
            color = "green"

        st.markdown(f"<h3 style='color:{color}'>{verdict}</h3>", unsafe_allow_html=True)
        st.progress(fraud_score)

        if detected_keywords or detected_emails:
            st.warning(f"Detected Fraud Indicators: {', '.join(detected_keywords + detected_emails)}")

        # Highlight suspicious keywords in description
        highlighted_desc = escape(job_description)
        for kw in detected_keywords + detected_emails:
            highlighted_desc = re.sub(re.escape(kw), f"<mark>{kw}</mark>", highlighted_desc, flags=re.IGNORECASE)

        st.subheader("Highlighted Job Description")
        st.markdown(f"<p style='font-family:monospace'>{highlighted_desc}</p>", unsafe_allow_html=True)

        # Option to export results
        export_df = pd.DataFrame({
            "Company Name": [company_name],
            "Fraud Score": [fraud_score],
            "Detected Keywords": [', '.join(detected_keywords + detected_emails)],
            "Verdict": [verdict]
        })
        st.download_button("📥 Export Results as CSV", export_df.to_csv(index=False), "fraud_check.csv")
