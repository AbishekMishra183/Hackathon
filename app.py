"""
UAReady Email Validator — Streamlit UI
Hackathon-ready: clean, fast, EAI/SMTPUTF8/IDNA2008 compliant.
"""
import sys
import os

# Ensure the project root is on sys.path so `validator` package is found
# regardless of the working directory Streamlit is launched from.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st
from email_validator import validate_email

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="UAReady Email Validator",
    page_icon="✉️",
    layout="centered",
)

if "page" not in st.session_state:
    st.session_state.page = "home"

if "email_input" not in st.session_state:
    st.session_state.email_input = ""

if "last_result" not in st.session_state:
    st.session_state.last_result = None

if "should_navigate_to_success" not in st.session_state:
    st.session_state.should_navigate_to_success = False

# ── Navigate to success page if needed ──────────────────────────────────────
if st.session_state.should_navigate_to_success and st.session_state.last_result:
    st.session_state.should_navigate_to_success = False
    st.switch_page("pages/success.py")

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Fonts */
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* Header */
.ua-header {
    text-align: center;
    padding: 2rem 0 1.5rem 0;
}
.ua-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2rem;
    font-weight: 600;
    letter-spacing: -0.03em;
    color: #0f172a;
    margin: 0;
}
.ua-subtitle {
    font-size: 0.9rem;
    color: #64748b;
    margin-top: 0.4rem;
}
.ua-badge {
    display: inline-block;
    font-size: 0.72rem;
    font-family: 'IBM Plex Mono', monospace;
    background: #f1f5f9;
    border: 1px solid #e2e8f0;
    color: #475569;
    padding: 0.15rem 0.55rem;
    border-radius: 999px;
    margin: 0.2rem 0.2rem 0 0.2rem;
}

/* Result cards */
.result-valid {
    background: #f0fdf4;
    border: 1.5px solid #86efac;
    border-left: 5px solid #22c55e;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    margin-top: 1rem;
}
.result-invalid {
    background: #fff1f2;
    border: 1.5px solid #fda4af;
    border-left: 5px solid #ef4444;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    margin-top: 1rem;
}
.result-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.15rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
}
.result-label.valid { color: #15803d; }
.result-label.invalid { color: #b91c1c; }

/* Detail rows */
.detail-row {
    display: flex;
    gap: 0.6rem;
    align-items: flex-start;
    margin: 0.35rem 0;
    font-size: 0.88rem;
}
.detail-key {
    color: #64748b;
    min-width: 180px;
    flex-shrink: 0;
}
.detail-val {
    font-family: 'IBM Plex Mono', monospace;
    color: #0f172a;
    word-break: break-all;
}
.detail-val.highlight {
    background: #fef9c3;
    padding: 0 4px;
    border-radius: 4px;
}
.detail-val.nepal {
    color: #b45309;
    background: #fef3c7;
    padding: 0 6px;
    border-radius: 4px;
}

/* Tags */
.tag {
    display: inline-block;
    font-size: 0.72rem;
    font-family: 'IBM Plex Mono', monospace;
    padding: 0.12rem 0.5rem;
    border-radius: 999px;
    margin: 0.1rem;
}
.tag-yes  { background:#dcfce7; color:#166534; }
.tag-no   { background:#f1f5f9; color:#475569; }
.tag-warn { background:#fef9c3; color:#92400e; }
.tag-nepal{ background:#fef3c7; color:#b45309; }

/* Divider */
.ua-divider { border:none; border-top:1px solid #e2e8f0; margin:1rem 0; }

/* Standards note */
.standards-note {
    font-size: 0.8rem;
    color: #64748b;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin-top: 0.8rem;
    line-height: 1.5;
}

/* Error list */
.error-item {
    font-size: 0.88rem;
    margin: 0.2rem 0;
    color: #991b1b;
}
.error-item::before { content: "• "; font-weight:600; }

/* Sample pills */
.sample-label {
    font-size:0.78rem;
    color:#94a3b8;
    margin-bottom:0.3rem;
}
.sample-pill {
    display: inline-block;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.78rem;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    margin: 0.15rem;
    cursor: pointer;
    color: #334155;
}
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="ua-header">
  <p class="ua-title">Innovators United UA Email Validator</p>
</div>
""", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div>
    <input
        id="email"
        type="text"
        placeholder="Enter email to validate"
        style="
            width:100%;
            padding:0.7rem;
            border-radius:8px;
            border:1px solid #cbd5e1;
            margin-bottom:10px;
        "
    />

    <div
        id="submit"
        role="button"
        style="
            width:100%;
            padding:0.7rem;
            background:#2563eb;
            color:white;
            border:none;
            border-radius:8px;
            cursor:pointer;
            text-align:center;
        "
    >
        Submit
    </div>
</div>
""", unsafe_allow_html=True)
if "email_value" not in st.session_state:
    st.session_state.email_value = ""

# ── Validation ────────────────────────────────────────────────────────────────
target = st.session_state.get("email_value", "").strip()

# run only if value exists
if target:

    try:
        result = validate_email(target)

        if result.is_valid:
            st.session_state.last_result = {
                "original_input": result.original,
                "normalized": result.normalized,
                "local_part": result.local_part,
                "local_script": result.local_script,
                "domain_unicode": result.domain_unicode,
                "domain_punycode": result.domain_punycode,
                "is_eai": result.is_eai,
                "is_idn_domain": result.is_idn_domain,
                "smtputf8_required": result.smtputf8_required,
                "is_nepal_domain": result.is_nepal_domain,
            }

            st.session_state.should_navigate_to_success = True
            st.rerun()

        else:
            error_html = "".join(
                f"<div class='error-item'>{e}</div>" for e in result.errors
            )

            st.markdown(f"""
<div class="result-invalid">
  <div class="result-label invalid">INVALID</div>
  <div style="margin-top:0.5rem">{error_html}</div>
</div>
""", unsafe_allow_html=True)

    except Exception as e:
        st.error(str(e))           
# ── Email Sender Section ─────────────────────────────────────────────────────
import smtplib
from email.message import EmailMessage

st.markdown("<hr class='ua-divider'>", unsafe_allow_html=True)


if st.session_state.last_result:

    with st.form("send_email_form"):

        sender_name = st.text_input(
            "Your Name",
            placeholder="Innovators United"
        )

        recipient_email = st.text_input(
            "Recipient Email",
            value=st.session_state.last_result["normalized"]
        )

        subject = st.text_input(
            "Subject",
            value="UAReady Email Validation Result"
        )

        custom_message = st.text_area(
            "Custom Message",
            value="Your email has been successfully validated."
        )

        send_btn = st.form_submit_button(
            "Send Email",
            use_container_width=True,
            type="primary"
        )

    if send_btn:

        try:
            gmail_user = st.secrets["GMAIL_USER"]
            gmail_password = st.secrets["GMAIL_APP_PASSWORD"]

            msg = EmailMessage()

            msg["Subject"] = subject
            msg["From"] = gmail_user
            msg["To"] = recipient_email

            msg.set_content(f"""
Hello,

{custom_message}

""")

            with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
                smtp.starttls()
                smtp.login(gmail_user, gmail_password)
                smtp.send_message(msg)

            st.success("Email sent successfully.")

        except Exception as e:
            st.error(f"Failed to send email: {e}")
# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;font-size:0.75rem;color:#94a3b8;'>"
    " Team Innovators United"
    "</div>",
    unsafe_allow_html=True,
)