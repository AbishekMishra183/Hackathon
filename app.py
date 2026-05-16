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
  <p class="ua-title">✉ UAReady Email Validator</p>
  <p class="ua-subtitle">Unicode-Aware Email &amp; Domain Validation</p>
  <span class="ua-badge">RFC 6531 EAI</span>
  <span class="ua-badge">SMTPUTF8</span>
  <span class="ua-badge">IDNA2008</span>
  <span class="ua-badge">NFC Normalized</span>
</div>
""", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

SAMPLES = [
    "राम@नेपाल.नेपाल",
    "用户@例子.公司",
    "θσερ@εχαμπλε.ψομ",
    "user@example.com",
]

col_input, col_btn = st.columns([5, 1], gap="small")

with col_input:
    email_input = st.text_input(
        "Email address",
        placeholder="Enter any email — Unicode, IDN, or ASCII",
        label_visibility="collapsed",
        key="email_input",
    )

with col_btn:
    submitted = st.button("Submit", use_container_width=True, type="primary")

# Sample quick-fill (rendered as hint text; user copies manually in Streamlit)
st.markdown(
    "<div class='sample-label'>Try a sample:</div>" +
    "".join(f"<span class='sample-pill'>{s}</span>" for s in SAMPLES),
    unsafe_allow_html=True,
)

# ── Validation ────────────────────────────────────────────────────────────────
if st.session_state.page == "success" and st.session_state.last_result:
    success = st.session_state.last_result
    st.success("✅ Email submitted successfully!")
    st.markdown(f"""
<div class='result-valid'>
  <div class='result-label valid'>Delivered to inbox</div>
  <div class='detail-row'>
    <span class='detail-key'>Original email:</span>
    <span class='detail-val'>{success["original_input"]}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Normalized:</span>
    <span class='detail-val'>{success["normalized"]}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Local-part:</span>
    <span class='detail-val'>{success["local_part"]}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Script detected:</span>
    <span class='detail-val'>{success["local_script"]}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Domain (Unicode):</span>
    <span class='detail-val'>{success["domain_unicode"]}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Domain (Punycode):</span>
    <span class='detail-val highlight'>{success["domain_punycode"]}</span>
  </div>
</div>
""", unsafe_allow_html=True)
    st.markdown("<div class='standards-note'>📘 Your email has been validated and submitted in this UA-style demo.</div>", unsafe_allow_html=True)
    if st.button("Send another email", use_container_width=True, type="secondary"):
        st.session_state.page = "home"
        st.session_state.last_result = None
    st.stop()

if submitted:
    target = email_input.strip()
    if not target:
        st.warning("Please enter an email address.")
    else:
        result = validate_email(target)

        if result.is_valid:
            st.session_state.page = "success"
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
            success = st.session_state.last_result
            st.success("✅ Email submitted successfully!")
            st.markdown(f"""
<div class='result-valid'>
  <div class='result-label valid'>Delivered to inbox</div>
  <div class='detail-row'>
    <span class='detail-key'>Original email:</span>
    <span class='detail-val'>{success['original_input']}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Normalized:</span>
    <span class='detail-val'>{success['normalized']}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Local-part:</span>
    <span class='detail-val'>{success['local_part']}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Script detected:</span>
    <span class='detail-val'>{success['local_script']}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Domain (Unicode):</span>
    <span class='detail-val'>{success['domain_unicode']}</span>
  </div>
  <div class='detail-row'>
    <span class='detail-key'>Domain (Punycode):</span>
    <span class='detail-val highlight'>{success['domain_punycode']}</span>
  </div>
</div>
""", unsafe_allow_html=True)
            st.markdown("<div class='standards-note'>📘 Your email has been validated and submitted in this UA-style demo.</div>", unsafe_allow_html=True)
            if st.button("Send another email", use_container_width=True, type="secondary"):
                st.session_state.page = "home"
                st.session_state.last_result = None
            st.stop()

        else:
            error_html = "".join(
                f"<div class='error-item'>{e}</div>" for e in result.errors
            )
            st.markdown(f"""
<div class="result-invalid">
  <div class="result-label invalid">❌ INVALID</div>
  <div style="margin-top:0.5rem">{error_html}</div>
</div>
""", unsafe_allow_html=True)

# ── Footer ───────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;font-size:0.75rem;color:#94a3b8;'>"
    "UAReady · RFC 6530/6531/6532 · IDNA2008 · SMTPUTF8 · Unicode NFC"
    "</div>",
    unsafe_allow_html=True,
)