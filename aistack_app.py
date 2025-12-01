import os
import json
import requests
import streamlit as st
import certifi

os.environ["SSL_CERT_FILE"] = certifi.where()

# ----------------------------------------------------
# KNOWLEDGE BASE
# ----------------------------------------------------
AISTACK_KB = {
    "finance": {
        "use_cases": [
            "forecasting", "variance analysis", "close process", "scenario modelling"
        ],
        "tools": ["Abacum", "Pigment", "DataSnipper", "BlackLine"],
        "llms": {
            "premium": ["Claude Sonnet", "DeepSeek V3", "GPT 4 class models"],
            "mid": ["Qwen3 72B", "GLM 4.5"],
            "free": ["Llama 3 via Groq", "Mixtral"]
        },
        "deployment": [
            "Upload raw CSV or ledger",
            "Ask engine for forecasting scenarios",
            "Export narrative into FP and A slides",
            "Build automated variance walk"
        ]
    },

    "marketing": {
        "use_cases": [
            "ad copy", "campaign ideation", "persona research", "video scripts"
        ],
        "tools": ["Jasper", "Copy.ai", "Writer", "Canva AI"],
        "llms": {
            "premium": ["GPT 4 class", "Claude Sonnet"],
            "mid": ["Gemini Flash", "Qwen midsize"],
            "free": ["Llama 3", "Mixtral"]
        },
        "deployment": [
            "Feed brand guidelines",
            "Generate multi angle creatives",
            "Export to Canva or HubSpot",
            "Run A B variations"
        ]
    },

    "sales": {
        "use_cases": [
            "personalized outreach", "call scoring", "CRM routing"
        ],
        "tools": ["HubSpot", "Apollo", "Gong"],
        "llms": {
            "premium": ["Claude Sonnet", "GPT 4 class"],
            "mid": ["Gemini Flash", "Mistral Medium"],
            "free": ["Llama 3", "GLM 4 free"]
        },
        "deployment": [
            "Upload CRM data",
            "Select ICP and segment",
            "Generate outreach flows",
            "Push JSON into Zapier or n8n"
        ]
    }
}

SUPPORTED_DEPTS = list(AISTACK_KB.keys())


# ----------------------------------------------------
# GROQ LLM CALL
# ----------------------------------------------------
def call_llm(prompt):
    api_key = st.secrets.get("GROQ_API_KEY")

    if not api_key:
        return "Error. Missing Groq API key."

    url = "https://api.groq.com/openai/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=25)
        data = response.json()
    except Exception as e:
        return f"Network Error. {str(e)}"

    if "error" in data:
        return f"API Error. {data['error']}"

    if "choices" not in data:
        return f"Malformed Response. {data}"

    return data["choices"][0]["message"]["content"]


# ----------------------------------------------------
# LLM TIER PICKER
# ----------------------------------------------------
def pick_llm_tier(constraint):
    text = constraint.lower()
    if "free" in text or "budget" in text:
        return "free"
    if "enterprise" in text or "secure" in text:
        return "premium"
    return "mid"


# ----------------------------------------------------
# STREAMLIT APP UI
# ----------------------------------------------------
st.title("AISTACK. The AI Use Case Engine")
st.write("Stop guessing what to AI and when to AI. Start deploying with precision.")

# Department input
dept_choice = st.selectbox("Select Department", ["Choose"] + SUPPORTED_DEPTS)
dept_text = st.text_input("Or describe your department or need")

# Constraints
constraint_choice = st.selectbox("Select Budget or Constraint", ["mid", "free", "premium"])
constraint_text = st.text_input("Or describe constraint")

# Compute selected values
selected_dept = None
if dept_choice != "Choose":
    selected_dept = dept_choice
elif dept_text.strip() != "":
    selected_dept = dept_text.lower()

selected_constraint = constraint_text if constraint_text.strip() != "" else constraint_choice


# ----------------------------------------------------
# GENERATE STACK
# ----------------------------------------------------
if st.button("Generate AI Stack"):

    if not selected_dept:
        st.error("Select a department or describe your need.")
        st.stop()

    # Validate or classify department
    if selected_dept not in AISTACK_KB:
        st.warning("Department not found. Attempting classification.")
        for dept in SUPPORTED_DEPTS:
            if dept in selected_dept:
                selected_dept = dept
                break

    if selected_dept not in AISTACK_KB:
        st.error("Department not supported.")
        st.stop()

    tier = pick_llm_tier(selected_constraint)

    # Prompt
    system_prompt = f"""
    You are an AI Operator. Generate a complete AI stack.

    Return:
    Tools for department: {selected_dept}
    LLMs from tier: {tier}
    Top use cases
    A 7 day deployment plan
    Automation steps
    Risks or constraints

    Use clear bullet points.
    """

    output = call_llm(system_prompt)

    st.subheader("AI Stack Output")
    st.write(output)
