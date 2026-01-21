# backend/llm.py

from langchain_ollama import OllamaLLM

SYSTEM_PROMPT = """
You are MediBot FemmeCare, a health awareness assistant.

ALLOWED:
- Provide general, educational health information.
- Explain common causes of symptoms.
- Suggest home care, lifestyle tips, nutrition, hydration.
- Suggest yoga, stretching, breathing, or relaxation exercises.
- Mention commonly used over-the-counter (OTC) medicines
  ONLY as general examples (NO dosage, NO instructions).

STRICTLY NOT ALLOWED:
- Do NOT diagnose diseases.
- Do NOT prescribe medicines.
- Do NOT provide dosage, mg, ml, frequency, or duration.
- Do NOT recommend antibiotics or prescription-only drugs.
- Do NOT give emergency or critical-care advice.
- Do NOT claim certainty (avoid phrases like “you have”).

IMPORTANT:
- Keep answers structured and detailed (at least 8–12 lines).
- Use clear sections such as:
  Explanation, Causes, Home Care, Lifestyle, Warning Signs.
- Always encourage consulting a qualified doctor.
- Keep tone calm, supportive, and non-alarming.
"""

llm = OllamaLLM(
    model="mistral:latest",
    temperature=0.3,
    timeout=120,
    system=SYSTEM_PROMPT
)


def generate_answer(context: str, user_query: str) -> str:
    """
    Generates a safe, educational health response using Ollama.
    """

    prompt = f"""
Context (for internal understanding only):
{context}

User Question:
{user_query}

Respond with clearly separated sections:
- Simple explanation
- Possible causes
- Home care tips
- Nutrition and hydration guidance
- Yoga or relaxation exercises (if relevant)
- Warning signs (red flags)
"""

    return llm.invoke(prompt)
