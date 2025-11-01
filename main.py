import os
import sys

from fastapi import FastAPI

# Add project root to Python path to allow importing from other modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from api import api_contact  # Import the new contact router
from utils.logger import get_logger

logger = get_logger("api")

app = FastAPI(
    title="Contact Management API",
    description="API for managing contacts.",
    version="1.0.0",
)

# Include the contact endpoints
app.include_router(api_contact.router)


@app.get("/", tags=["Root"])
async def read_root():
    logger.info("Root endpoint was accessed.")
    return {"message": "Welcome to the Contact Management API!"}
