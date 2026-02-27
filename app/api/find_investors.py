from fastapi import APIRouter, HTTPException, Body
from app.services.ai_search import ai_search_service
from app.services.web_service import web_service
from app.services.db_service import db_service
from app.core.config import settings
from typing import Dict
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

router = APIRouter()

@router.post("/find-investors", tags=["AI Discovery"])
async def find_investors_workflow(payload: Dict[str, str] = Body(...)):
    entity_type = payload.get("entityType", "")
    sub_type = payload.get("subType", "")
    sector = payload.get("sector", "")
    geo = payload.get("geo", "")

    if not geo:
        raise HTTPException(status_code=400, detail="Geography (geo) is a required field.")

    try:
        logging.info(f"--- Starting AI Discovery Workflow (Strategy: '{settings.PROCESSING_STRATEGY}', Limit: {settings.DEBUG_FIRM_LIMIT or 'None'}) ---")

        logging.info("[STEP 1] Generating potential firm names with AI...")
        potential_firms = ai_search_service.find_investors(entity_type, sub_type, sector, geo)
        if not potential_firms:
            logging.warning("AI did not find any potential firms."); return {"message": "AI did not find any potential firms."}
        if isinstance(potential_firms[0], str):
            potential_firms = [{"firmName": name, "subType": "N/A"} for name in potential_firms]
        logging.info(f"AI suggested {len(potential_firms)} potential firms.")

        validated_firms_added = []
        processed_count = 0
        for i, firm_idea in enumerate(potential_firms, 1):
            firm_name_idea = firm_idea.get("firmName")
            logging.info(f"--- Evaluating Firm {i}/{len(potential_firms)}: '{firm_name_idea}' ---")

            if db_service.firm_exists(firm_name_idea, ""):
                continue

            processed_count += 1
            if settings.DEBUG_FIRM_LIMIT > 0 and processed_count > settings.DEBUG_FIRM_LIMIT:
                logging.warning(f"Reached debug limit of {settings.DEBUG_FIRM_LIMIT} new firms to process. Stopping workflow.")
                break

            logging.info(f"Processing new firm ({processed_count}/{settings.DEBUG_FIRM_LIMIT or 'N/A'})...")

            logging.info(f"[STEP 2] Finding potential websites...")
            website_urls = web_service.search_firm_websites(firm_name_idea)
            if not website_urls:
                logging.warning("No potential websites found for this firm.")
                continue

            found_valid_site = False
            for url in website_urls:
                if db_service.firm_exists("", url):
                    continue

                logging.info(f"[STEP 3] Attempting to deep scrape and process website: {url}")
                content = web_service.scrape_website_content(url)
                if not content: continue

                logging.info(f"[STEP 4] Executing '{settings.PROCESSING_STRATEGY}' Strategy...")
                if settings.PROCESSING_STRATEGY == "efficient":
                    result = ai_search_service.process_website_content(content, entity_type, sector, geo)
                    if isinstance(result, list):
                        if not result:
                            logging.warning(f"AI returned an empty list for {url}. Skipping.")
                            continue
                        result = result[0]

                    if not isinstance(result, dict) or not result.get("isValid"):
                        logging.warning(f"AI validation FAILED for {url}. Trying next website.")
                        continue

                    extracted_details = result.get("details", {})
                    contacts = result.get("contacts", [])
                else: # "thorough" strategy
                    if not ai_search_service.is_website_legit(content):
                        logging.warning(f"AI validation FAILED for {url}. Trying next website."); continue
                    extracted_details = ai_search_service.extract_firm_details(content)
                    contacts = ai_search_service.find_contacts(content)

                logging.info(f"Successfully validated and processed {url}.")
                found_valid_site = True

                logging.info(f"[STEP 5] Assembling and saving final data...")
                final_firm_data = {
                    "firmName": extracted_details.get("firmName", firm_name_idea), "website": url,
                    "entityType": entity_type, "subType": firm_idea.get("subType", "N/A"),
                    "address": extracted_details.get("address", "N/A"), "country": geo,
                    "companyLinkedIn": extracted_details.get("companyLinkedIn", "N/A"),
                    "about": extracted_details.get("about", "N/A"), "investmentStrategy": extracted_details.get("investmentStrategy", "N/A"),
                    "sector": sector, "sectorDetails": extracted_details.get("sectorDetails", "N/A"),
                    "stage": extracted_details.get("stage", "N/A"), "source": f"AI Discovery ({settings.PROCESSING_STRATEGY})",
                    "contacts": json.dumps(contacts)
                }
                if db_service.add_firm(final_firm_data):
                    validated_firms_added.append(final_firm_data)

                break

            if not found_valid_site:
                logging.warning(f"Could not find and validate any website for '{firm_name_idea}'.")

        logging.info(f"--- Workflow Complete. Added {len(validated_firms_added)} new firms. ---")
        return {"message": f"Workflow complete. Added {len(validated_firms_added)} new firms.", "newFirms": validated_firms_added}

    except Exception as e:
        logging.error("An unexpected error occurred during the workflow.", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")
