from fastapi import APIRouter, Form, Request

def create_integration_router(integration):
    router = APIRouter()

    @router.post(f'/{integration.integration_name}/authorize')
    async def authorize_integration(user_id: str = Form(...), org_id: str = Form(...)):
        return await integration.authorize(user_id, org_id)

    @router.get(f'/{integration.integration_name}/oauth2callback')
    async def oauth2callback_integration(request: Request):
        return await integration.callback(request)

    @router.post(f'/{integration.integration_name}/credentials')
    async def get_credentials_integration(user_id: str = Form(...), org_id: str = Form(...)):
        return await integration.get_credentials(user_id, org_id)

    @router.post(f'/{integration.integration_name}/load')
    async def get_items(credentials: str = Form(...)):
        return await integration.get_items(credentials)

    return router
