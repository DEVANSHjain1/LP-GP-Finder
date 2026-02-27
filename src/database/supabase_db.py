from supabase import create_client, Client

class SupabaseDB:
    def __init__(self, url: str, key: str):
        # self.url = url
        # self.key = key
        # self.client: Client = create_client(self.url, self.key)
        print("SupabaseDB initialized")

    def insert_company(self, data: dict):
        # company_data = {
        #     "name": data.get("Company Name"),
        #     "description": data.get("Investment Strategy"),
        #     "stage": data.get("Funding Stage"),
        #     "domain": "example.com" # You would parse this from the URL
        # }
        # # Insert into 'companies' table and get the id
        # company_id = self.client.table('companies').insert(company_data).execute().data[0]['id']

        # contacts_data = data.get("Key Contacts", [])
        # for contact in contacts_data:
        #     contact['company_id'] = company_id

        # self.client.table('contacts').insert(contacts_data).execute()
        print(f"Inserting company data: {data}")
