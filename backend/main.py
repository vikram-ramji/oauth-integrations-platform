from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from integrations.airtable import airtable_integration
from integrations.notion import notion_integration
from integrations.hubspot import hubspot_integration
from api import create_integration_router

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://localhost:4173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get('/')
def read_root():
    return {'Ping': 'Pong'}

app.include_router(create_integration_router(airtable_integration), prefix="/integrations")
app.include_router(create_integration_router(notion_integration), prefix="/integrations")
app.include_router(create_integration_router(hubspot_integration), prefix="/integrations")
