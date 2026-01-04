"""
Central configuration and environment loading
"""

import os
from dotenv import load_dotenv

# Load .env ONCE, at startup
load_dotenv()

OPENAI_MODEL = "gpt-4.1"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set. Check your .env file.")
