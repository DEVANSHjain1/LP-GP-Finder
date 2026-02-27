import google.generativeai as genai
import json

class GeminiExtractor:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')

    def extract(self, text: str) -> dict:
        prompt = f\"\"\"
You are a data extraction agent. I will give you the text content of a company's website (including their 'About' and 'Contact' pages). Extract the following in JSON format:
* Company Name
* Investment Strategy (Summary in 1 sentence)
* Funding Stage (Seed, Series A, Late Stage, Unknown)
* Key Contacts (List of objects with Name, Role, LinkedIn URL, Email).
If a field is not found, return 'null'. Do not hallucinate.

Website content:
{text}
\"\"\"
        try:
            response = self.model.generate_content(prompt)
            # The response.text might be enclosed in ```json ... ```, so we need to extract the JSON part.
            json_text = response.text.strip().replace('```json', '').replace('```', '').strip()
            return json.loads(json_text)
        except Exception as e:
            print(f"Error extracting data with Gemini: {e}")
            return {}
