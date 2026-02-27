import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # AI Configuration
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")
    AI_REQUEST_DELAY: int = int(os.getenv("AI_REQUEST_DELAY", 1))
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    # Web Scraping & Search Configuration
    GOOGLE_CUSTOM_SEARCH_API_KEY: str = os.getenv("GOOGLE_CUSTOM_SEARCH_API_KEY")
    GOOGLE_CUSTOM_SEARCH_ENGINE_ID: str = os.getenv("GOOGLE_CUSTOM_SEARCH_ENGINE_ID")
    FIRECRAWL_API_KEY: str = os.getenv("FIRECRAWL_API_KEY")

    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY")

    # Workflow & Debugging
    PROCESSING_STRATEGY: str = os.getenv("PROCESSING_STRATEGY", "efficient")
    DEBUG_FIRM_LIMIT: int = int(os.getenv("DEBUG_FIRM_LIMIT", 5))

    # AI Prompts
    PROMPT_FIND_INVESTORS: str = os.getenv("PROMPT_FIND_INVESTORS", "You are a specialized headhunter. Find 10 potential investment firms based on the following criteria.")
    PROMPT_VALIDATE_WEBSITE: str = os.getenv("PROMPT_VALIDATE_WEBSITE", "Is the following text from a website of an investment firm? Answer with only 'yes' or 'no'.")
    PROMPT_EXTRACT_FIRM_DETAILS: str = os.getenv("PROMPT_EXTRACT_FIRM_DETAILS", "Extract the firm's name, address, LinkedIn URL, about section, investment strategy, sector focus, and stage from the following text.")
    PROMPT_FIND_CONTACTS: str = os.getenv("PROMPT_FIND_CONTACTS", "Extract the names, roles, and emails of the key contacts from the following text.")
    PROMPT_PROCESS_WEBSITE: str = os.getenv("PROMPT_PROCESS_WEBSITE", "Analyze the following website content and determine if it is a valid investment firm. If it is, extract the firm's details and key contacts.")

settings = Settings()
