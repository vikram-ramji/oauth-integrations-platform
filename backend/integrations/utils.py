def get_integration_state_key(integration: str, org_id: str, user_id: str) -> str:
    """Generates a Redis key for storing OAuth state."""
    return f'{integration}:state:{org_id}:{user_id}'

def get_integration_credentials_key(integration: str, org_id: str, user_id: str) -> str:
    """Generates a Redis key for storing credentials."""
    return f'{integration}:credentials:{org_id}:{user_id}'