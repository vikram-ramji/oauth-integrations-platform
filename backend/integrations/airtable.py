# airtable.py

import json
import base64
from dotenv import load_dotenv
import os

import httpx
from .integration_item import IntegrationItem
from .oauth2_integration import OAuth2Integration

load_dotenv()

CLIENT_ID = os.getenv("AIRTABLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("AIRTABLE_CLIENT_SECRET")
REDIRECT_URI = 'http://localhost:8000/integrations/airtable/oauth2callback'
AUTHORIZATION_URL = f'https://airtable.com/oauth2/v1/authorize'
TOKEN_URL = 'https://airtable.com/oauth2/v1/token'
BASES_URL = 'https://api.airtable.com/v0/meta/bases'
SCOPE = 'data.records:read data.records:write data.recordComments:read data.recordComments:write schema.bases:read schema.bases:write'

class AirtableIntegration(OAuth2Integration):
    """
    Handles the OAuth2 flow and data fetching for the Airtable integration.
    """
    def __init__(self):
        super().__init__(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            authorization_url=AUTHORIZATION_URL,
            token_url=TOKEN_URL,
            scope=SCOPE,
            integration_name='airtable',
            with_pkce=True
        )

    async def _get_token_request_payload(self, code: str, saved_state_data: dict) -> dict:
        """
        Prepares the data and headers for the token exchange request for Airtable.
        Airtable requires HTTP Basic Auth for the token request and does not want client_id or client_secret in the body.
        """
        payload = await super()._get_token_request_payload(code, saved_state_data)
        
        # Airtable does not expect client_id or client_secret in the form data when using Basic Auth
        payload['data'].pop('client_id', None)
        payload['data'].pop('client_secret', None)
        
        # Airtable expects client_id and client_secret to be in a Basic auth header
        encoded_client_id_secret = base64.b64encode(f'{self.client_id}:{self.client_secret}'.encode()).decode()
        headers = {
            'Authorization': f'Basic {encoded_client_id_secret}',
            'Content-Type': 'application/x-www-form-urlencoded',
        }
        
        payload['headers'] = headers
        return payload
    
    def create_integration_item_metadata_object(
        self, response_json: dict, item_type: str, parent_id=None, parent_name=None
    ) -> IntegrationItem:
        parent_id = None if parent_id is None else parent_id + '_Base'
        item_id = response_json.get('id')
        if item_id:
            item_id = str(item_id) + '_' + item_type
        
        integration_item_metadata = IntegrationItem(
            id=item_id,
            name=response_json.get('name'),
            type=item_type,
            parent_id=parent_id,
            parent_path_or_name=parent_name,
        )

        return integration_item_metadata
    
    async def fetch_items(
        self, access_token: str, url: str, aggregated_response: list, offset=None
    ) -> None:
        """Fetching the list of bases"""
        params = {'offset': offset} if offset is not None else {}
        headers = {'Authorization': f'Bearer {access_token}'}
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers, params=params)

        response.raise_for_status()
        data = response.json()
        results = data.get('bases', [])
        offset = data.get('offset')

        for item in results:
            aggregated_response.append(item)

        if offset:
            await self.fetch_items(access_token, url, aggregated_response, offset)
        return
    
    async def get_items(self, credentials) -> list[IntegrationItem]:
        credentials = json.loads(credentials)
        list_of_integration_item_metadata = []
        list_of_responses = []

        await self.fetch_items(credentials.get('access_token'), BASES_URL, list_of_responses)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            for response in list_of_responses:
                list_of_integration_item_metadata.append(
                    self.create_integration_item_metadata_object(response, 'Base')
                )
                tables_response = await client.get(
                    f'{BASES_URL}/{response.get("id")}/tables',
                    headers={'Authorization': f'Bearer {credentials.get("access_token")}'}
                )
                tables_response.raise_for_status()
                tables_data = tables_response.json()
                for table in tables_data['tables']:
                    list_of_integration_item_metadata.append(
                        self.create_integration_item_metadata_object(
                            table,
                            'Table',
                            response.get('id', None),
                            response.get('name', None),
                        )
                    )

        return list_of_integration_item_metadata

airtable_integration = AirtableIntegration()
