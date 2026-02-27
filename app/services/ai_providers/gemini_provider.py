import google.generativeai as genai
from app.core.config import settings
import json
import logging

class GeminiProvider:
    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("Gemini API key is not set in the environment variables.")
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        logging.info(f"GeminiProvider initialized with model: {settings.GEMINI_MODEL}")

    def make_request(self, prompt: str, response_mime_type: str = "application/json") -> any:
        logging.info("Making request to Gemini API...")
        try:
            generation_config = genai.types.GenerationConfig(
                response_mime_type=response_mime_type
            )
            response = self.model.generate_content(prompt, generation_config=generation_config)

            if response_mime_type == "application/json":
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError:
                    logging.error("Failed to decode JSON from Gemini response. Raw text: %s", response.text)
                    clean_text = response.text.strip().replace('```json', '').replace('```', '').strip()
                    try:
                        return json.loads(clean_text)
                    except json.JSONDecodeError:
                        logging.error("Failed to decode JSON even after cleaning markdown. Returning empty dict.")
                        return {}
            else: # For "text/plain"
                return response.text

        except Exception as e:
            logging.error(f"An error occurred during Gemini API request: {e}", exc_info=True)
            return {} if response_mime_type == "application/json" else ""
