import time
from app.core.config import settings
from app.services.ai_providers import get_ai_provider

class AISearchService:
    def __init__(self):
        self.provider = get_ai_provider()
        self.delay = settings.AI_REQUEST_DELAY
        print(f"AI Search Service initialized with provider: {self.provider.__class__.__name__}")
        if self.delay > 0:
            print(f"Enforcing a {self.delay}-second delay between AI calls.")

    def _enforce_delay(self):
        if self.delay > 0:
            print(f"  -> Enforcing {self.delay}s delay...")
            time.sleep(self.delay)

    def find_investors(self, entity_type: str, sub_type: str, sector: str, geo: str) -> list:
        self._enforce_delay()
        prompt = f'{settings.PROMPT_FIND_INVESTORS}\\n\\n// Search Criteria:\\n// Entity Type: "{entity_type}"\\n// Specific Type: "{sub_type}"\\n// Sector Focus: "{sector}"\\n// Geography: "{geo}"'
        return self.provider.make_request(prompt)

    def is_website_legit(self, website_content: str) -> bool:
        self._enforce_delay()
        if not website_content or len(website_content) < 150: return False
        prompt = f"{settings.PROMPT_VALIDATE_WEBSITE}\\n\\n--- Website Content ---\\n{website_content[:4000]}"
        response = self.provider.make_request(prompt, response_mime_type="text/plain")
        return "yes" in response.lower()

    def extract_firm_details(self, website_content: str) -> dict:
        self._enforce_delay()
        prompt = f"{settings.PROMPT_EXTRACT_FIRM_DETAILS}\\n\\n--- Website Content ---\\n{website_content}"
        return self.provider.make_request(prompt)

    def find_contacts(self, website_content: str) -> list:
        self._enforce_delay()
        prompt = f"{settings.PROMPT_FIND_CONTACTS}\\n\\n--- Website Content ---\\n{website_content}"
        return self.provider.make_request(prompt)

    def process_website_content(self, website_content: str, entity_type: str, sector: str, geo: str) -> dict:
        self._enforce_delay()
        prompt = (
            f"{settings.PROMPT_PROCESS_WEBSITE}\\n\\n"
            f"**User's Search Criteria:**\\n"
            f"- Entity Type: \\"{entity_type}\\"\\n"
            f"- Sector: \\"{sector}\\"\\n"
            f"- Geography: \\"{geo}\\"\\n\\n"
            f"--- Website Content ---\\n{website_content}"
        )
        return self.provider.make_request(prompt)

ai_search_service = AISearchService()
