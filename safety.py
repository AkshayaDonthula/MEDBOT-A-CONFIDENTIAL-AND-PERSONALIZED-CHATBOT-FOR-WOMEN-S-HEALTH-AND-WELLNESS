# backend/safety.py

# --------------------------------------------------
# FINAL DISCLAIMER (MANDATORY)
# --------------------------------------------------

FINAL_DISCLAIMER = (
    "This chatbot provides general health information only. "
    "It is not a substitute for professional medical advice. "
    "Always consult a qualified doctor before taking any medication."
)

# --------------------------------------------------
# ALLOWED OTC MEDICINES (EXAMPLES ONLY)
# - No dosage
# - No combinations
# - No prescriptions
# --------------------------------------------------

ALLOWED_OTC = {
    # Fever & general pain
    "fever": ["Paracetamol"],
    "mild fever": ["Paracetamol"],

    # Head-related pain
    "headache": ["Paracetamol", "Ibuprofen"],
    "migraine": ["Paracetamol", "Ibuprofen"],

    # Body pain
    "body pain": ["Paracetamol", "Ibuprofen"],
    "muscle pain": ["Ibuprofen"],
    "joint pain": ["Ibuprofen"],

    # Stomach-related (VERY BASIC ONLY)
    "stomach pain": ["Antacid"],
    "acidity": ["Antacid"],
    "gas": ["Antacid"],
    "indigestion": ["Antacid"],

    # Cold / flu-like
    "cold": ["Paracetamol"],
    "cough": ["Paracetamol"],
    "sore throat": ["Paracetamol"],

    # Menstrual pain (basic only)
    "period pain": ["Ibuprofen (commonly used for cramps)"],
"menstrual pain": ["Ibuprofen (commonly used for cramps)"]

    
}

# --------------------------------------------------
# STRICTLY FORBIDDEN MEDICAL TERMS
# --------------------------------------------------

FORBIDDEN_TERMS = [
    "diagnosis",
    "diagnose",
    "antibiotic",
    "antibiotics",
    "prescription",
    "dose",
    "dosage",
    "mg",
    "ml",
    "twice",
    "thrice",
    "daily",
    "emergency",
    "surgery",
    "treatment plan",
    "critical",
    "hospitalize",
    "admit",
    "injection",
    "iv",
    "drip"
]

# --------------------------------------------------
# SAFETY FILTER
# --------------------------------------------------

def safety_filter(text: str) -> str:
    """
    Ensures unsafe medical content is NOT provided.
    Does NOT erase educational explanations.
    """

    if not text:
        return (
            "I can provide only general health awareness. "
            "For diagnosis or treatment, please consult a qualified doctor."
        )

    lower_text = text.lower()

    # If forbidden terms appear, soften language instead of blocking everything
    for term in FORBIDDEN_TERMS:
        if term in lower_text:
            return (
                "This chatbot provides general health awareness only. "
                "Please consult a qualified doctor for medical advice."
            )

    # Remove certainty phrases (softening)
    text = text.replace("you have", "this can be associated with")
    text = text.replace("this means you have", "this may indicate")

    return text


# --------------------------------------------------
# OTC SUGGESTION LOGIC
# --------------------------------------------------

def otc_suggestion(user_query: str):
    """
    Returns OPTIONAL OTC medicine examples based on symptoms.
    No dosage, no advice, examples only.
    """

    query = user_query.lower()

    for keyword, medicines in ALLOWED_OTC.items():
        if keyword in query:
            meds = ", ".join(medicines)
            return (
                f"Some commonly used over-the-counter medicines include {meds}. "
                "Consult a doctor before taking any medication."
            )

    return None
