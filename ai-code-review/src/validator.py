import os
import sys
from dotenv import load_dotenv

def load_env() -> None:
    """Load environment variables from the .env file."""
    load_dotenv()

def validate_env() -> str:
    """
    Validate that required environment variables are present.
    
    Returns:
        str: GEMINI_API_KEY value if valid
        
    Raises:
        SystemExit: If GEMINI_API_KEY is missing or is a placeholder
    """
    load_env()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        print("ERROR: GEMINI_API_KEY not found in environment.")
        print("  1. Copy .env.example to .env: copy .env.example .env")
        print("  2. Add your Gemini API key to the .env file")
        print("  3. Get your key at: https://aistudio.google.com/apikey")
        sys.exit(1)

    if api_key == "your_gemini_api_key_here":
        print("WARNING: Using placeholder GEMINI_API_KEY.")
        print("  Replace with your actual key in the .env file.")
        sys.exit(1)

    return api_key

if __name__ == "__main__":
    key = validate_env()
    print("GEMINI_API_KEY validated successfully")
    sys.exit(0)