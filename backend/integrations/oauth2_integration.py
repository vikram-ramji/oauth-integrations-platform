import asyncio
import base64
import hashlib
import json
import secrets

from fastapi import HTTPException, Request
from fastapi.responses import HTMLResponse
import httpx

from .utils import get_integration_state_key, get_integration_credentials_key
from redis_client import add_key_value_redis, delete_key_redis, get_value_redis


class OAuth2Integration:
    def __init__(self, client_id, client_secret, redirect_uri, authorization_url, token_url, scope, integration_name, with_pkce=False):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.authorization_url = authorization_url
        self.token_url = token_url
        self.scope = scope
        self.integration_name = integration_name
        self.owner = 'user'
        self.with_pkce = with_pkce

    async def authorize(self, user_id: str, org_id: str) -> str:
        """
        Builds the authorization URL for the user to visit.
        """
        if not user_id or not isinstance(user_id, str) or not user_id.strip():
            raise HTTPException(status_code=400, detail='user_id must be a non-empty string')
        if not org_id or not isinstance(org_id, str) or not org_id.strip():
            raise HTTPException(status_code=400, detail='org_id must be a non-empty string')
        
        state_data_for_redis = {
            'state': secrets.token_urlsafe(32),
            'user_id': user_id,
            'org_id': org_id,
        }
        
        state_data_for_url = {
            'state': state_data_for_redis['state'],
            'user_id': user_id,
            'org_id': org_id,
        }

        auth_url_params = {
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': self.scope,
            'owner': self.owner,
            'response_type': 'code',
            'state': base64.urlsafe_b64encode(json.dumps(state_data_for_url).encode('utf-8')).decode('utf-8')
        }

        if self.with_pkce:
            code_verifier = secrets.token_urlsafe(32)
            state_data_for_redis['code_verifier'] = code_verifier
            m = hashlib.sha256()
            m.update(code_verifier.encode('utf-8'))
            code_challenge = base64.urlsafe_b64encode(m.digest()).decode('utf-8').replace('=', '')
            auth_url_params['code_challenge'] = code_challenge
            auth_url_params['code_challenge_method'] = 'S256'
            
        await add_key_value_redis(
            get_integration_state_key(self.integration_name, org_id, user_id),
            json.dumps(state_data_for_redis),
            expire=600
        )
        
        url = httpx.URL(self.authorization_url, params=auth_url_params)
        return str(url)

    async def callback(self, request: Request) -> HTMLResponse:
        """
        Handles the OAuth2 callback from the provider.
        """
        if request.query_params.get('error'):
            raise HTTPException(status_code=400, detail=f"OAuth error: {request.query_params.get('error_description', request.query_params.get('error'))}")
        
        code = request.query_params.get('code')
        encoded_state = request.query_params.get('state')
        if not code or not encoded_state:
            raise HTTPException(status_code=400, detail='Missing code or state in the callback request.')
        
        try:
            state_from_url = json.loads(base64.urlsafe_b64decode(encoded_state))
        except (json.JSONDecodeError, TypeError, ValueError):
            raise HTTPException(status_code=400, detail='Invalid state format.')

        user_id = state_from_url.get('user_id')
        org_id = state_from_url.get('org_id')
        state_token = state_from_url.get('state')

        if not all([user_id, org_id, state_token]):
            raise HTTPException(status_code=400, detail='Incomplete state information.')

        saved_state_str = await get_value_redis(get_integration_state_key(self.integration_name, org_id, user_id))
        if not saved_state_str:
            raise HTTPException(status_code=400, detail='State has expired or is invalid. Please try again.')

        saved_state_data = json.loads(saved_state_str)

        if state_token != saved_state_data.get('state'):
            raise HTTPException(status_code=400, detail='State does not match. CSRF attack suspected.')
        
        token_request = await self._get_token_request_payload(code, saved_state_data)

        post_kwargs = {
            'headers': token_request.get('headers'),
        }
        if 'data' in token_request:
            post_kwargs['data'] = token_request.get('data')
        if 'json' in token_request:
            post_kwargs['json'] = token_request.get('json')

        # Exclude None values from post_kwargs
        post_kwargs = {k: v for k, v in post_kwargs.items() if v is not None}

        async with httpx.AsyncClient(timeout=30.0) as client:
            response, _ = await asyncio.gather(
                client.post(
                    self.token_url,
                    **post_kwargs
                ),
                delete_key_redis(get_integration_state_key(self.integration_name, org_id, user_id)),
            )

        if response.status_code != 200:
            error_details = response.json()
            error_message = error_details.get('message', 'Failed to obtain access token.')
            raise HTTPException(status_code=response.status_code, detail=f"Token exchange failed: {error_message}")

        await add_key_value_redis(
            get_integration_credentials_key(self.integration_name, org_id, user_id),
            json.dumps(response.json()),
            expire=3600
        )

        close_window_script = """
        <html>
            <head>
                <script>
                    window.close();
                </script>
            </head>
            <body>Authentication successful. You can close this window.</body>
        </html>
        """
        return HTMLResponse(content=close_window_script)

    async def _get_token_request_payload(self, code: str, saved_state_data: dict) -> dict:
        """
        Prepares the data and headers for the token exchange request.
        This can be overridden by subclasses for specific provider requirements.
        """
        form_data = {
            'grant_type': 'authorization_code',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'redirect_uri': self.redirect_uri,
            'code': code,
        }
        
        # Handle PKCE if a verifier is present in the saved state
        if 'code_verifier' in saved_state_data:
            form_data['code_verifier'] = saved_state_data['code_verifier']

        return {'data': form_data, 'headers': None}

    async def get_credentials(self, user_id: str, org_id: str) -> dict:
        """
        Retrieves the OAuth2 credentials for the frontend.
        """
        if not user_id or not isinstance(user_id, str) or not user_id.strip():
            raise HTTPException(status_code=400, detail='user_id must be a non-empty string')
        if not org_id or not isinstance(org_id, str) or not org_id.strip():
            raise HTTPException(status_code=400, detail='org_id must be a non-empty string')
            
        credentials_object = await get_value_redis(get_integration_credentials_key(self.integration_name, org_id, user_id))
        if not credentials_object:
            raise HTTPException(status_code=400, detail='No credentials found.')
        
        credentials = json.loads(credentials_object)
        if not credentials:
            raise HTTPException(status_code=400, detail='No credentials found.')
        
        await delete_key_redis(get_integration_credentials_key(self.integration_name, org_id, user_id))
        return credentials
