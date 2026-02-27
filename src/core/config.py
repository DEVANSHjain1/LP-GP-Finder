import os

class Config:
    GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
    GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
