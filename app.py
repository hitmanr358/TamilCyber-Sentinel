
import streamlit as st
from datetime import datetime
import re
import ipaddress
from urllib.parse import urlparse
from streamlit_mic_recorder import speech_to_text

# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="TamilCyber Sentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------
# PURPLE & BLACK THEME
# ---------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0D0B14;
    color: #F5F3FF;
}

[data-testid="stSidebar"] {
    background-color: #171224;
}

h1, h2, h3 {
    color: #C084FC;
}

.stButton > button {
    background-color: #9B5CFF;
    color: white;
    border: none;
    border-radius: 10px;
}

.stButton > button:hover {
    background-color: #7C3AED;
    color: white;
    border: 1px solid #C084FC;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
[data-testid="stToolbar"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)
# ---------------------------------------
# CYBER POLICE THEME
# ---------------------------------------

st.markdown("""
<style>
.stApp {
    background: #081426;
    color: #EAF2FF;
}
[data-testid="stSidebar"] {
    background: #101F35;
    border-right: 1px solid #203B5C;
}
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #38BDF8;
}
.subtitle {
    color: #A9BCD3;
    font-size: 15px;
}
.dashboard-card {
    background: linear-gradient(135deg, #142B46, #102038);
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #254667;
    margin-bottom: 12px;
}
.card-title {
    color: #A9BCD3;
    font-size: 14px;
}
.card-value {
    color: #38BDF8;
    font-size: 28px;
    font-weight: bold;
}
div.stButton > button {
    background: #087EBD;
    color: white;
    border-radius: 10px;
    border: none;
    min-height: 46px;
    font-weight: bold;
}
div.stButton > button:hover {
    background: #0EA5E9;
    color: white;
}
textarea {
    border-radius: 10px !important;
}
h1, h2, h3 {
    color: #EAF2FF !important;
}
[data-testid="stMetric"] {
    background: #142B46;
    padding: 15px;
    border-radius: 12px;
    border: 1px solid #254667;
}
.footer {
    text-align: center;
    color: #8299B5;
    font-size: 12px;
    padding: 20px;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------
# HEADER
# ---------------------------------------

st.markdown(
    '<div class="main-title">🛡️ TamilCyber Sentinel</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI-Powered Multilingual Cyber Threat Detection | தமிழ் • English • Tanglish</div>',
    unsafe_allow_html=True
)

st.divider()

# ---------------------------------------
# EXISTING DETECTION RULES
# ---------------------------------------

rules = {
    "OTP Fraud": (35, [
        "otp", "share otp", "otp anupu",
        "otp sollunga", "otp அனுப்பவும்",
        "ஓடிபி அனுப்பவும்", "verification code"
    ]),

    "Banking / UPI Fraud": (30, [
        "bank account blocked", "bank account block",
        "account block aagum", "upi pin",
        "bank details", "atm pin",
        "வங்கி கணக்கு முடக்கப்படும்"
    ]),

    "Phishing": (30, [
        "click this link", "click here",
        "unknown link", "verify your account"
    ]),

    "Fake Job Scam": (25, [
        "pay to get job",
        "job guaranteed", "job offer",
        "registration fee kattunga",
        "பதிவு கட்டணம் செலுத்தவும்"
    ]),

    "Impersonation": (25, [
        "bank manager", "police officer",
        "customer care", "calling from bank"
    ]),

    "Payment Scam": (20, [
        "send money", "pay immediately",
        "transfer money", "payment required",
        "panam anupu", "பணம் அனுப்பவும்",
        "உடனே பணம் அனுப்பவும்"
    ]),

    "Prize Scam": (30, [
        "you won", "congratulations",
        "claim your prize", "lucky draw",
        "lottery winner", "cash prize",
        "prize money",
        "பரிசு வென்றுள்ளீர்கள்",
        "பரிசு கிடைத்துள்ளது",
        "லாட்டரி", "பரிசு தொகை",
        "neenga winner", "parisu",
        "prize win aachu",
        "claim pannunga"
    ]),

    "Fake Loan Scam": (30, [
        "instant loan approved",
        "guaranteed loan",
        "loan without documents",
        "pay advance fee",
        "loan processing fee",
        "loan approval fee",
        "instant cash loan",
        "கடன் உடனே கிடைக்கும்",
        "முன்பணம் செலுத்துங்கள்",
        "கடன் பெற கட்டணம்",
        "உடனடி கடன்",
        "ஆவணங்கள் தேவையில்லை",
        "முன்பணம்",
        "கடன் வழங்க கட்டணம்",
        "கடன் ஒப்புதல்",
        "udane loan kidaikkum",
        "loan venuma",
        "advance fee anuppunga",
        "loan approve aachu",
        "without documents loan",
        "loan approve pannuvom",
        "processing fee pay pannunga",
        "loan ku processing fee",
        "loan amount transfer pannuvom",
        "loan venumna"
    ])
}

loan_terms = [
    "வீட்டுக் கடன்",
    "வீட்டுக்கடன்",
    "home loan",
    "home-loan"
]

loan_promotion_terms = [
    "முன்தேர்வு செய்யப்பட்டுள்ளீர்கள்",
    "குறைந்த வட்டி விகிதங்கள்",
    "குறைந்தபட்ச ஆவணங்கள்",
    "விரைவான ஒப்புதல்",
    "சிறப்புப் பண்டிகைக் காலச் சலுகைகள்",
    "pre-approved",
    "prequalified",
    "low interest rates",
    "minimal documents",
    "quick approval"
]

# ---------------------------------------
# LANGUAGE DETECTION
# ---------------------------------------

def detect_language(message):

    if any('\u0B80' <= c <= '\u0BFF' for c in message):
        return "Tamil"

    tanglish_words = [
        "unga", "ungal", "enna", "pannunga",
        "aagum", "irukku", "illai", "macha",
        "sollunga", "anupu", "venum", "epdi",
        "neenga", "aachu", "panna", "anuppunga"
    ]

    words = (
        message.lower()
        .replace("!", "")
        .replace(".", "")
        .replace(",", "")
        .replace("?", "")
        .split()
    )

    if any(word in tanglish_words for word in words):
        return "Tanglish"

    return "English"


def detect_suspicious_urls(message):

    url_pattern = r'(?i)\b(?:https?://|www\.)[^\s<>()]+'
    urls = re.findall(url_pattern, message)

    suspicious_reasons = []

    shorteners = [
        "bit.ly", "tinyurl.com", "t.co",
        "is.gd", "cutt.ly", "shorturl.at"
    ]

    for url in urls:

        url = url.rstrip(".,!?;:'\"")

        if url.lower().startswith("www."):
            url = "https://" + url

        parsed = urlparse(url)
        hostname = parsed.hostname or ""

        if not hostname:
            continue

        hostname = hostname.lower()

        if "@" in parsed.netloc:
            suspicious_reasons.append("URL contains @ character")

        if any(hostname == s or hostname.endswith("." + s)
               for s in shorteners):
            suspicious_reasons.append("URL shortener detected")

        try:
            ipaddress.ip_address(hostname)
            suspicious_reasons.append("IP address used as website")
        except ValueError:
            pass

        if any(label.startswith("xn--")
               for label in hostname.split(".")):
            suspicious_reasons.append("Punycode domain detected")

    return urls, list(set(suspicious_reasons))

# ---------------------------------------
# THREAT DETECTION ENGINE
# ---------------------------------------

def scan_message(message):

    threats = []
    matched = []
    score = 0

    for category, details in rules.items():

        weight, keywords = details

        found = [
            word for word in keywords
            if word in message.lower()
        ]

        if found:
            threats.append(category)
            matched.extend(found)
            score += weight

    lower_message = message.lower()

    if (
        any(term in lower_message for term in loan_terms)
        and any(term in lower_message for term in loan_promotion_terms)
    ):
        threats.append("Loan Promotion - Needs Verification")
        matched.append("Loan promotion keywords")

    # Suspicious URL detection
    urls, url_reasons = detect_suspicious_urls(message)

    if urls:
        matched.append("URL detected: " + ", ".join(urls))

    if url_reasons:
        threats.append("Suspicious URL")
        matched.extend(url_reasons)
        score += 30

    score = min(score, 100)

    if score >= 75:
        level = "CRITICAL"
    elif score >= 50:
        level = "HIGH"
    elif score >= 25:
        level = "MEDIUM"
    else:
        level = "LOW"

    return threats, matched, score, level


# ---------------------------------------
# RISK EXPLANATIONS
# ---------------------------------------

risk_details = {
    "LOW": {
        "name": "SAFE / LOW RISK",
        "tamil": "குறைந்த ஆபத்து. சந்தேகத்திற்குரிய முக்கிய வார்த்தைகள் கண்டறியப்படவில்லை.",
        "english": "No major suspicious keywords detected.",
        "advice": "Continue to stay alert. Never share OTP or PIN."
    },
    "MEDIUM": {
        "name": "SUSPICIOUS / MEDIUM RISK",
        "tamil": "சந்தேகத்திற்குரிய செய்தியாக இருக்கலாம். கவனமாக சரிபார்க்கவும்.",
        "english": "Suspicious patterns detected. Verify the sender.",
        "advice": "Do not click unknown links or share personal details."
    },
    "HIGH": {
        "name": "DANGEROUS / HIGH RISK",
        "tamil": "அதிக ஆபத்துள்ள செய்தி. பணம் அல்லது தனிப்பட்ட தகவல்களை பகிர வேண்டாம்.",
        "english": "Multiple dangerous scam indicators detected.",
        "advice": "Do not respond. Verify independently with the official organization."
    },
    "CRITICAL": {
        "name": "DANGEROUS / CRITICAL RISK",
        "tamil": "மிகவும் ஆபத்தான செய்தி. உடனடியாக எச்சரிக்கையாக இருங்கள்.",
        "english": "Critical scam indicators detected.",
        "advice": "Do not click links, transfer money or share OTP, PIN or passwords."
    }
}

# ---------------------------------------
# SESSION STATISTICS
# ---------------------------------------

if "scan_count" not in st.session_state:
    st.session_state.scan_count = 0

if "history" not in st.session_state:
    st.session_state.history = []

# ---------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------
def go_to_analysis():
    st.session_state["navigation"] = "🔍 Analyse Message"


def go_to_about():
    st.session_state["navigation"] = "ℹ️ About Project"

def go_to_dashboard():
    st.session_state["navigation"] = "🏠 Dashboard"

with st.sidebar:

    st.markdown("## 🛡️ CYBER COMMAND")

    st.caption("TamilCyber Sentinel")

    st.divider()

    page = st.radio(
    "NAVIGATION",
    [
        "🏠 Dashboard",
        "🔍 Analyse Message",
        "ℹ️ About Project"
    ],
    key="navigation"
)

    st.divider()

    st.markdown("### 🌐 Supported Languages")

    st.write("🇮🇳 Tamil")
    st.write("🔤 English")
    st.write("💬 Tanglish")

    st.divider()

    st.caption("Hackathon Prototype | 2026")


# ---------------------------------------
# DASHBOARD
# ---------------------------------------

if page == "🏠 Dashboard":

    st.subheader("📊 Security Dashboard")

    status_col, time_col = st.columns(2)

    with status_col:
        st.success("🟢 SYSTEM STATUS: ACTIVE")

    with time_col:
        st.info(
            "🕒 " + datetime.now().strftime("%d-%m-%Y | %I:%M:%S %p")
        )

    st.write(
        "Welcome to TamilCyber Sentinel. "
        "Your multilingual cyber threat detection platform."
    )
    nav1, nav2 = st.columns(2)

    with nav1:
        st.button(
            "🔍 Analyse Message",
            use_container_width=True,
            on_click=go_to_analysis
        )

    with nav2:
        st.button(
            "ℹ️ About Project",
            use_container_width=True,
            on_click=go_to_about
        )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Scans Completed",
            st.session_state.scan_count
        )

    with col2:
        st.metric(
            "Threat Categories",
            len(rules)
        )

    with col3:
        st.metric(
            "Supported Languages",
            3
        )

    st.divider()
    st.subheader("📊 Risk Distribution")

    risk_counts = {
        "LOW": 0,
        "MEDIUM": 0,
        "HIGH": 0,
        "CRITICAL": 0
    }

    for scan in st.session_state.history:
        risk = scan["risk"]

        if risk in risk_counts:
            risk_counts[risk] += 1

    st.bar_chart(risk_counts)
    st.divider()

    st.subheader("🕒 Recent Scan History")

    if st.session_state.history:

        recent_scans = st.session_state.history[-5:]

        for scan in reversed(recent_scans):

            st.write(
                f"🕒 {scan['time']} | "
                f"Risk: {scan['risk']} | "
                f"Score: {scan['score']}/100"
            )

    else:

        st.info("No scans available yet.")

    st.subheader("🚨 Detection Capabilities")

    categories = list(rules.keys())

    cols = st.columns(3)

    for i, category in enumerate(categories):

        with cols[i % 3]:

            st.markdown(
                f"""
                <div class="dashboard-card">
                    <div class="card-title">THREAT DETECTION</div>
                    <div style="font-size:17px;font-weight:bold;color:#38BDF8">
                        {category}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.info(
        "Open 'Analyse Message' from the sidebar "
        "to check a suspicious message."
    )

    st.subheader("🛡️ Cyber Safety Guidelines")

    st.write("• Never share OTP, PIN or passwords.")
    st.write("• Avoid unknown links.")
    st.write("• Verify bank messages using official channels.")
    st.write("• Never pay advance fees for suspicious job offers.")
    st.write("• Report suspected cyber fraud promptly.")


# ---------------------------------------
# MESSAGE ANALYSIS
# ---------------------------------------

elif page == "🔍 Analyse Message":

    st.button(
    "⬅️ Back to Dashboard",
    on_click=go_to_dashboard
)

    st.subheader("🔍 Cyber Threat Analysis")

    st.write(
        "Enter a suspicious message for multilingual risk analysis."
    )
    st.write(
    "Enter a suspicious message for multilingual risk analysis."
    )
    voice_language = st.selectbox(
        "🎤 Voice Input Language",
        ["Tamil", "English"]
    )

    voice_code = "ta-IN" if voice_language == "Tamil" else "en-IN"

    voice_text = speech_to_text(
        language=voice_code,
        start_prompt="🎤 Start Voice Input",
        stop_prompt="⏹️ Stop Recording",
        just_once=True,
        key="voice_input"
    )

    if voice_text:
        st.session_state["message_input"] = voice_text

    with st.form("analysis_form"):

        message = st.text_area(
            "Enter suspicious message:",
            placeholder=(
                "Example: Unga bank account block aagum. "
                "OTP anupu."
            ),
            height=150,
            key="message_input"
        )

        analyse = st.form_submit_button(
            "🔍 Analyse Message",
            use_container_width=True
        )

    if analyse:

        if not message.strip():

            st.warning("Please enter a message first.")

        else:

            language = detect_language(message)

            threats, matched, score, level = scan_message(message)

            

            st.session_state.scan_count += 1

            details = risk_details[level]

            st.session_state.history.append({
                "time": datetime.now().strftime("%H:%M:%S"),
                "risk": level,
                "score": score
            })

            st.divider()

            st.subheader("📋 Analysis Report")

            st.write("**Detected Language:**", language)

            st.metric(
                "Risk Score",
                f"{score}/100"
            )

            if level == "LOW":

                st.success("🟢 " + details["name"])

            elif level == "MEDIUM":

                st.warning("🟡 " + details["name"])

            else:

                st.error("🔴 " + details["name"])

            st.progress(score / 100)

            st.subheader("🌐 Risk Explanation")

            st.write("**தமிழ்:**", details["tamil"])

            st.write("**English:**", details["english"])

            st.divider()

            st.subheader("🚨 Threat Categories")

            if threats:

                for threat in threats:
                    st.write("⚠️", threat)

            else:

                st.success("No known threat category detected.")

            st.subheader("🔎 Matched Keywords")

            if matched:

                st.write(", ".join(matched))

            else:

                st.write("No known suspicious keywords matched.")

            st.divider()

            st.subheader("🛡️ Safety Recommendations")

            st.info(details["advice"])

            st.caption(
                "Important: This is a rule-based prototype. "
                "It cannot guarantee that a message is safe. "
                "Unusual or new scams may not be detected."
            )

            report = f"""
TAMILCYBER SENTINEL
CYBER THREAT ANALYSIS REPORT
----------------------------

Detected Language: {language}
Risk Score: {score}/100
Risk Level: {level}

Threat Categories:
{', '.join(threats) if threats else 'None'}

Matched Keywords:
{', '.join(matched) if matched else 'None'}

Tamil Explanation:
{details['tamil']}

English Explanation:
{details['english']}

Safety Recommendations:
{details['advice']}

Note: This is a rule-based prototype.
"""

            st.download_button(
                label="📥 Download Analysis Report",
                data=report,
                file_name="TamilCyber_Sentinel_Report.txt",
                mime="text/plain",
                use_container_width=True
            )


# ---------------------------------------
# ABOUT PROJECT
# ---------------------------------------

elif page == "ℹ️ About Project":

    st.button(
    "⬅️ Back to Dashboard",
    on_click=go_to_dashboard
)

    st.subheader("🛡️ About TamilCyber Sentinel")

    st.write(
        """
        TamilCyber Sentinel is a multilingual cyber threat
        detection prototype designed to identify suspicious
        messages written in Tamil, English and Tanglish.
        """
    )

    st.markdown("### 🎯 Main Objectives")

    st.write("• Identify common cyber scams.")
    st.write("• Detect suspicious multilingual messages.")
    st.write("• Provide understandable risk explanations.")
    st.write("• Improve cyber safety awareness.")

    st.markdown("### ⚙️ Technologies")

    st.write("• Python")
    st.write("• Streamlit")
    st.write("• Rule-based keyword detection")

    st.markdown("### 🔐 Supported Threats")

    for category in rules:
        st.write("•", category)

    st.markdown("### ⚠️ Disclaimer")

    st.write(
        "TamilCyber Sentinel is a hackathon prototype "
        "and not an official police or government service. "
        "Detection results may contain false positives "
        "and false negatives."
    )
    st.divider()

    st.markdown("### 🔄 How It Works")

    st.write("1. User enters a suspicious message.")
    st.write("2. System identifies the language.")
    st.write("3. Threat detection engine checks suspicious keywords.")
    st.write("4. Risk score and risk level are calculated.")
    st.write("5. Safety recommendations are displayed.")

    st.markdown("### 🚀 Future Enhancements")

    st.write("• AI and Machine Learning integration.")
    st.write("• Real-time cyber threat intelligence.")
    st.write("• Advanced phishing URL detection.")
    st.write("• Persistent scan history.")


# ---------------------------------------
# FOOTER
# ---------------------------------------

st.markdown(
    """
    <div class="footer">
        🛡️ TamilCyber Sentinel |
        Multilingual Cyber Threat Detection |
        Hackathon Prototype
    </div>
    """,
    unsafe_allow_html=True
)
