"""
UAReady Email Validator — Success Page
Displays the validated email in a mailbox-style success view.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Email Sent Successfully",
    page_icon="✉️",
    layout="centered",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Fonts */
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* Success card */
.success-card {
    background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
    border: 2px solid #22c55e;
    border-radius: 12px;
    padding: 2rem;
    margin: 2rem 0;
    box-shadow: 0 4px 12px rgba(34, 197, 94, 0.15);
}

.success-header {
    text-align: center;
    margin-bottom: 2rem;
}

.success-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 2.5rem;
    font-weight: 600;
    color: #15803d;
    margin: 0;
}

.success-subtitle {
    font-size: 1rem;
    color: #059669;
    margin-top: 0.5rem;
}

/* Detail rows */
.detail-row {
    display: flex;
    gap: 0.8rem;
    align-items: flex-start;
    margin: 1rem 0;
    padding: 1rem;
    background: rgba(255, 255, 255, 0.7);
    border-radius: 8px;
    border-left: 4px solid #22c55e;
}

.detail-key {
    color: #0f172a;
    font-weight: 600;
    min-width: 180px;
    flex-shrink: 0;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.9rem;
}

.detail-val {
    font-family: 'IBM Plex Mono', monospace;
    color: #0f172a;
    word-break: break-all;
    flex: 1;
}

.detail-val.highlight {
    background: #fef9c3;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
}

.detail-val.nepal {
    color: #b45309;
    background: #fef3c7;
    padding: 0.25rem 0.5rem;
    border-radius: 4px;
}

/* Tags */
.tag {
    display: inline-block;
    font-size: 0.72rem;
    font-family: 'IBM Plex Mono', monospace;
    padding: 0.35rem 0.75rem;
    border-radius: 999px;
    margin: 0.25rem;
    font-weight: 500;
}

.tag-yes  { background: #dcfce7; color: #166534; border: 1px solid #86efac; }
.tag-no   { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }
.tag-warn { background: #fef9c3; color: #92400e; border: 1px solid #fcd34d; }
.tag-nepal { background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }

/* Divider */
.divider {
    border: none;
    border-top: 1px solid #e5e7eb;
    margin: 1.5rem 0;
}

/* Message text */
.message-text {
    font-size: 0.95rem;
    color: #64748b;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 1rem;
    margin: 1rem 0;
    line-height: 1.6;
}

/* Button section */
.button-section {
    text-align: center;
    margin-top: 2rem;
}

/* Footer */
.footer {
    text-align: center;
    font-size: 0.75rem;
    color: #94a3b8;
    margin-top: 3rem;
}
</style>
""", unsafe_allow_html=True)

# ── Check if result is available ─────────────────────────────────────────────
if "last_result" not in st.session_state or st.session_state.last_result is None:
    st.error(" No email data found. Please validate an email first.")
    if st.button("← Back to Validator"):
        st.switch_page("app.py")
    st.stop()

result = st.session_state.last_result

# ── Success Header ────────────────────────────────────────────────────────────
st.markdown("""
<div class="success-card">
  <div class="success-header">
    <p class="success-title"> Sent Successfully</p>
    <p class="success-subtitle">Your email has been validated and delivered</p>
  </div>
</div>
""", unsafe_allow_html=True)
