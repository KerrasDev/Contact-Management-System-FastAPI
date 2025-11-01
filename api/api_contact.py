import os
import sys

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

# Add project root to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models.contact import Contact as ContactModel
from services.contact_service import ContactService, get_contact_service
from utils.logger import get_logger

# --- Setup ---
logger = get_logger("api.contacts")
router = APIRouter(prefix="/contacts", tags=["Contacts"])


# --- Pydantic Models for API Payloads ---


class ContactCreate(BaseModel):
    """Pydantic model for creating a new contact."""

    name: str = Field(..., min_length=1, max_length=50, description="Contact's name.")
    phone: str | None = Field(None, max_length=20, description="Phone number.")
    email: str | None = Field(None, max_length=100, description="Email address.")
    address: str | None = Field(None, max_length=200, description="Physical address.")


class ContactUpdate(BaseModel):
    """Pydantic model for updating a contact. All fields are optional."""

    name: str | None = Field(None, min_length=1, max_length=50)
    phone: str | None = Field(None, max_length=20)
    email: str | None = Field(None, max_length=100)
    address: str | None = Field(None, max_length=200)


# --- API Endpoints ---


@router.post("/", response_model=ContactModel, status_code=status.HTTP_201_CREATED)
def create_contact(
    contact_data: ContactCreate,
    service: ContactService = Depends(get_contact_service),
):
    """
    Create a new contact.

    This endpoint adds a new contact to the database with the provided information.
    The `name` field is required.

    - **contact_data**: A JSON object with the contact's details.
    - **Returns**: The newly created contact object, including its database ID.
    - **Raises**:
        - `422 Unprocessable Entity`: If validation fails (e.g., invalid email format).
        - `500 Internal Server Error`: For unexpected server-side errors.
    """
    try:
        logger.info(f"Attempting to create contact: {contact_data.name}")
        contact = service.add_contact(**contact_data.model_dump())
        return contact
    except ValueError as e:
        logger.error(f"Validation error creating contact: {e}")
        # Use 422 for validation errors, which is more specific than 400.
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid contact data: {e}"
        )
    except Exception as e:
        logger.critical(f"Unexpected error creating contact: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred.",
        )


@router.get("/", response_model=list[ContactModel])
def get_all_contacts(
    service: ContactService = Depends(get_contact_service),
    page: int = Query(1, ge=1, description="Page number to retrieve"),
    page_size: int = Query(
        10, ge=1, le=100, description="Number of contacts per page"
    ),
):
    """
    Retrieve a paginated list of all contacts.

    - **page**: The page number to fetch (starts at 1).
    - **page_size**: The number of items to include per page.
    - **Returns**: A list of contact objects for the requested page.
    """
    logger.info("Retrieving all contacts")
    contacts, _ = service.get_contacts_paginated(page=page, page_size=page_size)
    return contacts


@router.get("/search/", response_model=list[ContactModel])
def search_contacts(
    query: str = Query(..., min_length=1, description="Search term"),
    fuzzy: bool = Query(True, description="Use fuzzy matching for the search."),
    service: ContactService = Depends(get_contact_service),
):
    """
    Search for contacts by a query string.

    By default, this performs a fuzzy search across multiple fields.
    Set `fuzzy=false` to use a standard SQL LIKE search.

    - **query**: The search term to look for.
    - **fuzzy**: A boolean to enable or disable fuzzy matching.
    - **Returns**: A list of contacts that match the search criteria.
    """
    if fuzzy:
        logger.info(f"Performing fuzzy search for: '{query}'")
        return service.fuzzy_search_contacts(query)
    else:
        logger.info(f"Performing standard search for: '{query}'")
        return service.search_contacts(query)


@router.get("/{contact_id}", response_model=ContactModel)
def get_contact_by_id(
    contact_id: int, service: ContactService = Depends(get_contact_service)
):
    """Retrieve a single contact by its unique ID."""
    logger.info(f"Retrieving contact with ID: {contact_id}")
    contact = service.get_contact_by_id(contact_id)
    if not contact:
        logger.warning(f"Contact with ID {contact_id} not found for retrieval.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found"
        )
    return contact


@router.put(
    "/{contact_id}",
    response_model=ContactModel,
    responses={404: {"description": "Contact not found"}},
)
def update_contact(
    contact_id: int,
    contact_data: ContactUpdate,
    service: ContactService = Depends(get_contact_service),
):
    """
    Update an existing contact's details.

    Provide a JSON object with the fields you wish to update.
    Any fields not provided will remain unchanged.
    """
    logger.info(f"Attempting to update contact with ID: {contact_id}")
    update_payload = contact_data.model_dump(exclude_unset=True)
    if not update_payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update data provided."
        )

    try:
        updated_contact = service.update_contact(contact_id, **update_payload)
        if updated_contact is None:
            logger.warning(f"Contact with ID {contact_id} not found for update.")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contact not found"
            )
        return updated_contact
    except ValueError as e:
        logger.error(f"Validation error updating contact {contact_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid update data: {e}"
        )


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int, service: ContactService = Depends(get_contact_service)
):
    """
    Delete a contact by its unique ID.
    """
    logger.info(f"Attempting to delete contact with ID: {contact_id}")
    success = service.delete_contact(contact_id)
    if not success:
        logger.warning(f"Contact with ID {contact_id} not found for deletion.")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found"
        )
    return None
