import requests
import logging
from urllib.parse import urlparse, urljoin
from app.core.config import settings
from googleapiclient.discovery import build

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class WebService:
    def __init__(self):
        self.google_api_key = settings.GOOGLE_CUSTOM_SEARCH_API_KEY
        self.google_cse_id = settings.GOOGLE_CUSTOM_SEARCH_ENGINE_ID
        self.firecrawl_api_key = settings.FIRECRAWL_API_KEY
        self.firecrawl_url = "https://api.firecrawl.dev/v0/scrape"
        self.domain_blacklist = {
            "linkedin.com", "facebook.com", "twitter.com", "instagram.com",
            "youtube.com", "crunchbase.com", "pitchbook.com", "wikipedia.org"
        }
        self.team_page_keywords = ["team", "about", "people", "who-we-are", "our-firm"]
        logging.info("WebService initialized.")

    def _is_blacklisted(self, url: str) -> bool:
        try:
            domain = urlparse(url).netloc
            return any(blacklisted_domain in domain for blacklisted_domain in self.domain_blacklist)
        except:
            return True

    def search_firm_websites(self, firm_name: str) -> list[str]:
        query = f'"{firm_name}" official website'
        logging.info(f"Performing Google Custom Search with query: {query}")
        try:
            service = build("customsearch", "v1", developerKey=self.google_api_key)
            res = service.cse().list(q=query, cx=self.google_cse_id, num=5).execute()

            valid_links = []
            items = res.get('items', [])
            for item in items:
                link = item.get('link')
                if link and not self._is_blacklisted(link):
                    valid_links.append(link)
                elif link:
                    logging.warning(f"Found and skipped blacklisted website: {link}")

            logging.info(f"Found {len(valid_links)} potential websites.")
            return valid_links
        except Exception as e:
            logging.error(f"An error occurred during Google Custom Search: {e}", exc_info=True)
            return []

    def scrape_website_content(self, url: str) -> str | None:
        logging.info(f"Performing deep scrape starting with: {url}")
        main_page_data = self._firecrawl_scrape(url)
        if not main_page_data:
            return None

        main_content = main_page_data.get("content", "")
        team_page_url = self._find_team_page_url(url, main_page_data.get("links", []))

        if team_page_url:
            logging.info(f"Found potential team page: {team_page_url}. Scraping...")
            team_page_data = self._firecrawl_scrape(team_page_url)
            if team_page_data:
                team_content = team_page_data.get("content", "")
                combined_content = f"--- Main Page Content ---\\n{main_content}\\n\\n--- Team Page Content ---\\n{team_content}"
                logging.info(f"Successfully combined content from main and team pages.")
                return combined_content

        logging.info("No team page found or scraped. Using main page content only.")
        return main_content

    def _firecrawl_scrape(self, url: str) -> dict | None:
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {self.firecrawl_api_key}"}
        payload = {"url": url, "pageOptions": {"includeLinks": True}}

        try:
            response = requests.post(self.firecrawl_url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            if data.get("success"):
                return data.get("data")
            else:
                logging.error(f"Firecrawl API failed to scrape {url}. Reason: {data.get('error')}")
                return None
        except requests.exceptions.RequestException as e:
            logging.error(f"An error occurred during Firecrawl request for {url}: {e}", exc_info=True)
            return None

    def _find_team_page_url(self, base_url: str, links: list) -> str | None:
        for link in links:
            for keyword in self.team_page_keywords:
                if keyword in link.lower():
                    return urljoin(base_url, link)
        return None

web_service = WebService()
