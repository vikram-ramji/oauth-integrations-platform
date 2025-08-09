# hubspot.py

import json
from fastapi import HTTPException
import httpx
import os

from .oauth2_integration import OAuth2Integration
from .integration_item import IntegrationItem
from dotenv import load_dotenv

load_dotenv()
CLIENT_ID = os.getenv("HUBSPOT_CLIENT_ID")
CLIENT_SECRET = os.getenv("HUBSPOT_CLIENT_SECRET")
REDIRECT_URI = 'http://localhost:8000/integrations/hubspot/oauth2callback'
AUTHORIZATION_URL = 'https://app-na2.hubspot.com/oauth/authorize'
TOKEN_URL = 'https://api.hubapi.com/oauth/v1/token'
CONTACTS_URL = 'https://api.hubapi.com/crm/v3/objects/contacts'
SCOPE = 'crm.objects.contacts.read'

class HubSpotIntegration (OAuth2Integration):
    """
    Handles the OAuth2 flow and data fetching for the HubSpot integration.
    """
    def __init__(self):
        super().__init__(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            authorization_url=AUTHORIZATION_URL,
            token_url=TOKEN_URL,
            scope=SCOPE,
            integration_name='hubspot',
        )
    
    def _create_item(self, result) -> IntegrationItem:
        """
        Creates an IntegrationItem object from a HubSpot contact result.
        """
        properties = result.get('properties', {})
        first_name = properties.get('firstname', '')
        last_name = properties.get('lastname', '')
        full_name = f"{first_name} {last_name}".strip()

        item = IntegrationItem(
            id=result.get('id'),
            type="HubSpot Contact",
            name=full_name,
            creation_time=properties.get('createdate'),
            last_modified_time=properties.get('lastmodifieddate'),
            visibility=True,
        )
        return item

    async def get_items(self, credentials) -> list[IntegrationItem]:
        """
        Aggregates all metadata relevant for a HubSpot integration by fetching contacts.
        """
        credentials = json.loads(credentials)
        access_token = credentials.get('access_token')
        if not access_token:
            raise HTTPException(status_code=400, detail='No access token found in credentials.')
        
        properties_to_fetch = "firstname,lastname,createdate,lastmodifieddate"
        params = {'properties': properties_to_fetch}
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                CONTACTS_URL,
                headers={
                    'Authorization': f'Bearer {access_token}',
                },
                params=params
            )

        response.raise_for_status()
        results = response.json().get('results', [])
        return [self._create_item(result) for result in results]

hubspot_integration = HubSpotIntegration()