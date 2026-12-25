
import streamlit as st

st.set_page_config(
    page_title="TamilCyber Sentinel",
    page_icon="🛡️",
    layout="centered"
)

st.title("🛡️ TamilCyber Sentinel")
st.subheader("AI-Powered Multilingual Cyber Threat Detection")

st.write(
    "Analyse suspicious messages in Tamil, English and Tanglish."
)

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
    ]),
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

def detect_language(message):
    if any('\u0B80' <= c <= '\u0BFF' for c in message):
        return "Tamil"

    tanglish_words = [
        "unga", "ungal", "enna", "pannunga",
        "aagum", "irukku", "illai", "macha",
        "sollunga", "anupu", "venum", "epdi",
        "neenga", "aachu", "panna", "anuppunga"
    ]

    words = message.lower().replace("!", "").replace(".", "").replace(",", "").replace("?", "").split()

    if any(word in tanglish_words for word in words):
        return "Tanglish"

    return "English"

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

st.divider()

message = st.text_area(
    "Enter a suspicious message:",
    placeholder="Example: Unga bank account block aagum. OTP anupu."
)

if st.button("🔍 Analyse Message", use_container_width=True):

    if not message.strip():
        st.warning("Please enter a message first.")

    else:
        language = detect_language(message)
        threats, matched, score, level = scan_message(message)

        st.subheader("Analysis Report")

        st.write("**Detected Language:**", language)
        st.write("**Threat Categories:**", threats or ["None detected"])
        st.write("**Matched Keywords:**", matched or ["None"])
        st.metric("Risk Score", f"{score}/100")

        if level == "CRITICAL":
            st.error("CRITICAL RISK")
        elif level == "HIGH":
            st.error("HIGH RISK")
        elif level == "MEDIUM":
            st.warning("MEDIUM RISK")
        else:
            st.success("LOW RISK")

        st.info(
            "Safety Advice: Never share OTP, PIN or passwords. "
            "Avoid suspicious links and verify the sender."
        )

st.caption(
    "TamilCyber Sentinel | Hackathon Prototype | "
    "Rule-based detection; results may contain false positives."
)
