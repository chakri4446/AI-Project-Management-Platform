
import os
import certifi

from dotenv import load_dotenv
from google import genai

# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv()

# Configure SSL certificates
os.environ["SSL_CERT_FILE"] = certifi.where()
os.environ["REQUESTS_CA_BUNDLE"] = certifi.where()

# Get Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Please check your .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=GEMINI_API_KEY)

# Gemini model
MODEL_NAME = "gemini-3.5-flash-lite"


# --------------------------------------------------
# COMMON GEMINI RESPONSE FUNCTION
# --------------------------------------------------

def generate_ai_response(prompt: str) -> str:
    """
    Sends a prompt to Gemini and returns the generated response.
    """

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if not response.text:
            return "AI could not generate a response. Please try again."

        return response.text

    except Exception as e:
        print(f"Gemini API Error: {type(e).__name__}: {e}")

        raise RuntimeError(
            "Unable to connect to the Gemini AI service. "
            "Please check your internet connection and SSL certificates."
        ) from e


# --------------------------------------------------
# 1. REQUIREMENT ANALYSIS
# --------------------------------------------------

def analyze_requirement(requirement_text: str) -> str:

    prompt = f"""
You are an AI assistant for a project management system.

Analyze the following software requirement.

Requirement:
{requirement_text}

Provide the following:

1. Requirement Type
2. Priority
3. Suggested Tasks
4. Potential Risks
5. Recommendation

Keep the response practical and concise.
"""

    return generate_ai_response(prompt)


# --------------------------------------------------
# 2. PROJECT RISK ANALYSIS
# --------------------------------------------------

def analyze_project_risks(project_context: str) -> str:

    prompt = f"""
You are an AI risk analyst for a software project management platform.

Analyze the project context below and identify practical risks.

For each important risk, provide:

1. Risk
2. Severity (LOW/MEDIUM/HIGH)
3. Why it matters
4. Recommended mitigation

Keep the response concise and actionable.

Project context:
{project_context}
"""

    return generate_ai_response(prompt)
