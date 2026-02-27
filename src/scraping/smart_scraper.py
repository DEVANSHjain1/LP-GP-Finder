from crawl4ai import AsyncWebCrawler

class SmartScraper:
    async def scrape(self, url: str) -> str:
        async with AsyncWebCrawler() as crawler:
            # Fetch Home Page
            result = await crawler.arun(url=url)
            main_text = result.markdown

            # Heuristic: Find sub-pages (About/Contact)
            # Crawl4AI extracts links automatically, filter them here
            important_links = self._filter_links(result.links, keywords=["contact", "team", "investor", "about"])

            # Fetch Sub-pages (Limit to 2 to save time)
            sub_page_texts = []
            for link in important_links[:2]:
                try:
                    sub_res = await crawler.arun(url=link)
                    sub_page_texts.append(sub_res.markdown)
                except Exception as e:
                    print(f"Error scraping {link}: {e}")

            return main_text + "\\n\\n" + "\\n".join(sub_page_texts)

    def _filter_links(self, links: list, keywords: list) -> list:
        filtered_links = []
        for link in links:
            for keyword in keywords:
                if keyword in link.lower():
                    filtered_links.append(link)
                    break
        return filtered_links
