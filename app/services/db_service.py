import logging
from typing import List, Dict, Any
from urllib.parse import urlparse
from app.core.config import settings
from supabase import create_client, Client

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DatabaseService:
    def __init__(self):
        self.client: Client = create_client(settings.DATABASE_URL, settings.SUPABASE_KEY)
        logging.info("DatabaseService initialized with Supabase.")

    def _get_root_domain(self, url: str) -> str:
        try:
            parsed_url = urlparse(url)
            domain_parts = parsed_url.netloc.split('.')
            if len(domain_parts) > 2 and domain_parts[-2] in ['co', 'com', 'org', 'net']:
                return '.'.join(domain_parts[-3:])
            return '.'.join(domain_parts[-2:])
        except:
            return ''

    def get_all_firms(self) -> List[Dict[str, Any]]:
        logging.info("Reading all firms from the database.")
        try:
            response = self.client.table('firms').select("*").execute()
            return response.data
        except Exception as e:
            logging.error(f"Error fetching firms: {e}", exc_info=True)
            return []

    def firm_exists(self, firm_name: str, website: str) -> bool:
        logging.info(f"Checking for duplicates of '{firm_name}' or website '{website}'")
        try:
            # Check by firm name
            response = self.client.table('firms').select("id").ilike('firmName', f'%{firm_name}%').execute()
            if response.data:
                logging.warning(f"Duplicate found based on firm name: '{firm_name}'")
                return True

            # Check by domain
            new_domain = self._get_root_domain(website)
            if not new_domain:
                return False

            response = self.client.table('firms').select("id").eq('root_domain', new_domain).execute()
            if response.data:
                logging.warning(f"Duplicate found based on root domain: '{new_domain}'")
                return True

        except Exception as e:
            logging.error(f"Error checking if firm exists: {e}", exc_info=True)
        return False

    def add_firm(self, firm_data: Dict[str, Any]) -> bool:
        firm_name = firm_data.get('firmName', 'Unknown Firm')
        website = firm_data.get('website', '')
        logging.info(f"Attempting to add firm: '{firm_name}'")

        if self.firm_exists(firm_name, website):
            return False

        try:
            firm_data["root_domain"] = self._get_root_domain(website)
            self.client.table('firms').insert(firm_data).execute()
            logging.info(f"Successfully added firm: '{firm_name}'")
            return True
        except Exception as e:
            logging.error(f"Failed to add firm '{firm_name}': {e}", exc_info=True)
            return False

    def delete_firm(self, firm_name: str) -> bool:
        logging.info(f"Attempting to delete firm: {firm_name}")
        try:
            response = self.client.table('firms').delete().eq('firmName', firm_name).execute()
            if response.data:
                logging.info(f"Successfully deleted firm: '{firm_name}'")
                return True
            logging.warning(f"Could not find firm to delete: '{firm_name}'")
            return False
        except Exception as e:
            logging.error(f"Error deleting firm: {e}", exc_info=True)
            return False

db_service = DatabaseService()
