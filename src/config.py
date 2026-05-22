import os
from dotenv import load_dotenv
from crewai import LLM

# Load environment variables from .env file
load_dotenv()

def get_llm(model_name="gemini-2.5-flash", temperature=0.7):
    """
    Returns an instance of CrewAI's LLM class configured with the Gemini API key.
    We default to 'gemini-2.5-flash' for cost-effectiveness and speed.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing! Please set GEMINI_API_KEY in your .env file or environment."
        )
    
    # In modern CrewAI, Gemini models should be prefixed with 'gemini/'
    if not model_name.startswith("gemini/"):
        model = f"gemini/{model_name}"
    else:
        model = model_name
        
    return LLM(
        model=model,
        temperature=temperature,
        api_key=api_key
    )
