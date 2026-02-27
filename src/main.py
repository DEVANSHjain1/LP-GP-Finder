import asyncio
from src.core.config import Config
from src.search.google_search import GoogleSearch
from src.scraping.smart_scraper import SmartScraper
from src.ai.gemini_extractor import GeminiExtractor
from src.database.supabase_db import SupabaseDB

async def main():
    # 1. Configuration
    config = Config()

    # 2. Initialization
    google_search = GoogleSearch(api_key=config.GOOGLE_API_KEY, cse_id=config.GOOGLE_CSE_ID)
    scraper = SmartScraper()
    extractor = GeminiExtractor(api_key=config.GEMINI_API_KEY)
    db = SupabaseDB() # You will need to add your Supabase URL and key here

    # 3. The Query
    query = "AI startups investment strategy Bengaluru contact"

    # 4. Search
    search_results = google_search.search(query)
    urls = [result['link'] for result in search_results]

    for url in urls:
        print(f"Scraping {url}...")
        # 5. Scrape
        scraped_text = await scraper.scrape(url)

        # 6. Extract
        if scraped_text:
            extracted_data = extractor.extract(scraped_text)
            print(f"Extracted data: {extracted_data}")

            # 7. Store in DB
            if extracted_data:
                db.insert_company(extracted_data)

if __name__ == "__main__":
    asyncio.run(main())
