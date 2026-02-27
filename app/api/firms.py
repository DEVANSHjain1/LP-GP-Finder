from fastapi import APIRouter, HTTPException, Response
from app.services.db_service import db_service
import logging
import json
import pandas as pd

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

router = APIRouter()

@router.get("/firms", tags=["Firms"])
async def get_all_firms():
    logging.info("Received request to get all firms.")
    try:
        firms = db_service.get_all_firms()
        df = pd.DataFrame(firms)
        df = df.where(pd.notna(df), None)
        cleaned_firms = df.to_dict('records')

        formatted_firms = []
        for i, firm in enumerate(cleaned_firms):
            firm['id'] = i + 1
            contacts_str = firm.get('contacts', '[]')
            try:
                firm['contacts'] = json.loads(contacts_str) if isinstance(contacts_str, str) else []
            except (json.JSONDecodeError, TypeError):
                firm['contacts'] = []
            formatted_firms.append(firm)

        logging.info(f"Returning {len(formatted_firms)} firms to the frontend.")
        return formatted_firms
    except Exception as e:
        logging.error(f"Failed to get all firms: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to retrieve firms from the database.")

@router.delete("/firms/{firm_name}", tags=["Firms"], status_code=204)
async def delete_firm_by_name(firm_name: str):
    logging.info(f"Received request to delete firm: {firm_name}")
    if firm_name == "undefined":
        logging.warning("Received request to delete 'undefined' firm. Ignoring.")
        raise HTTPException(status_code=400, detail="Invalid firm name provided.")

    success = db_service.delete_firm(firm_name)
    if not success:
        raise HTTPException(status_code=404, detail="Firm not found.")

    return Response(status_code=204)
