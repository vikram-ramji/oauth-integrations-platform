# notion.py

import json
import base64
from fastapi import HTTPException
import httpx
from .integration_item import IntegrationItem
from .oauth2_integration import OAuth2Integration
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("NOTION_CLIENT_ID")
CLIENT_SECRET = os.getenv("NOTION_CLIENT_SECRET")

REDIRECT_URI = 'http://localhost:8000/integrations/notion/oauth2callback'
AUTHORIZATION_URL = 'https://api.notion.com/v1/oauth/authorize'
TOKEN_URL = 'https://api.notion.com/v1/oauth/token'
SEARCH_URL = 'https://api.notion.com/v1/search'

class NotionIntegration(OAuth2Integration):
    """
    Handles the OAuth2 flow and data fetching for the Notion integration.
    """
    def __init__(self):
        super().__init__(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            redirect_uri=REDIRECT_URI,
            authorization_url=AUTHORIZATION_URL,
            token_url=TOKEN_URL,
            scope=None,
            integration_name='notion'
        )

    async def _get_token_request_payload(self, code: str, saved_state_data: dict) -> dict:
        """
        Prepares the data and headers for the token exchange request for Notion.
        Notion requires HTTP Basic Auth for the token request.
        """
        encoded_client_id_secret = base64.b64encode(f'{self.client_id}:{self.client_secret}'.encode()).decode()
        
        json_data = {
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': self.redirect_uri,
        }
        
        headers = {
            'Authorization': f'Basic {encoded_client_id_secret}',
            'Content-Type': 'application/json',
        }

        # Notion expects the body to be JSON, not form data
        return {'json': json_data, 'headers': headers}

    def _recursive_dict_search(self, data, target_key):
        """Recursively search for a key in a dictionary of dictionaries."""
        if target_key in data:
            return data[target_key]
        for value in data.values():
            if isinstance(value, dict):
                result = self._recursive_dict_search(value, target_key)
                if result is not None:
                    return result
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        result = self._recursive_dict_search(item, target_key)
                        if result is not None:
                            return result
        return None

    def create_integration_item_metadata_object(
        self,
        response_json: dict,
    ) -> IntegrationItem:
        """creates an integration metadata object from the response"""
        properties = response_json.get('properties', {})
        name = self._recursive_dict_search(properties, 'content')

        parent = response_json.get('parent', {})
        parent_type = parent.get('type')
        
        if parent_type == 'workspace':
            parent_id = None
        else:
            parent_id = parent.get(parent_type) if parent_type else None

        name = self._recursive_dict_search(response_json, 'content') if name is None else name
        name = 'multi_select' if name is None else name
        obj_type = response_json.get('object', 'unknown')
        name = f"{obj_type} {name}"

        creation_time_str = response_json.get('created_time')
        last_modified_time_str = response_json.get('last_edited_time')

        creation_time = datetime.fromisoformat(creation_time_str.replace("Z", "+00:00")) if creation_time_str else None
        last_modified_time = datetime.fromisoformat(last_modified_time_str.replace("Z", "+00:00")) if last_modified_time_str else None

        integration_item_metadata = IntegrationItem(
            id=response_json.get('id'),
            type=obj_type,
            name=name,
            creation_time=creation_time,
            last_modified_time=last_modified_time,
            parent_id=parent_id,
        )

        return integration_item_metadata
    
    async def get_items(self, credentials) -> list[IntegrationItem]:
        """Aggregates all metadata relevant for a notion integration"""
        credentials_dict = json.loads(credentials)
        access_token = credentials_dict.get('access_token')
        if not access_token:
            raise HTTPException(status_code=400, detail='No access token found in credentials.')
        async with httpx.AsyncClient() as client:
            response = await client.post(
                SEARCH_URL,
                headers={
                    'Authorization': f'Bearer {access_token}',
                    'Notion-Version': '2022-06-28',
                },
            )

        if response.status_code == 200:
            results = response.json().get('results', [])
            list_of_integration_item_metadata = []
            for result in results:
                list_of_integration_item_metadata.append(
                    self.create_integration_item_metadata_object(result)
                )
            return list_of_integration_item_metadata
        return []


notion_integration = NotionIntegration()