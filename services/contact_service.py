"""
Business logic layer for contact operations
"""

# Import the fuzzy matching library.
# You may need to install it: pip install thefuzz[speedup]
from thefuzz import fuzz

from config.settings import settings
from database.db_manager import ContactRepository, get_contact_repository
from models.contact import Contact
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ContactService:
    """Business logic layer for contact operations with enhanced features"""

    def __init__(self, repository: ContactRepository | None = None):
        self.repo = repository or get_contact_repository()
        logger.info("ContactService initialized")

    def add_contact(
        self, name: str, phone: str = "", email: str = "", address: str = ""
    ) -> Contact:
        """
        Add a new contact with validation

        Args:
            name: Contact name (required)
            phone: Contact phone number
            email: Contact email address
            address: Contact physical address

        Returns:
            Contact: The created contact object

        Raises:
            ValueError: If contact validation fails
        """
        try:
            # Create and validate contact
            contact = Contact(name=name, phone=phone, email=email, address=address)

            # Insert into database
            contact_id = self.repo.insert_contact(contact)
            contact.id = contact_id

            logger.info(
                f"Contact added successfully: {contact.name} (ID: {contact.id})"
            )
            return contact

        except ValueError as e:
            logger.error(f"Contact validation failed: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to add contact '{name}': {e}")
            raise

    def get_all_contacts(self) -> list[Contact]:
        """
        Get all contacts

        Returns:
            List[Contact]: List of all contacts
        """
        try:
            contacts = self.repo.get_all_contacts()
            logger.debug(f"Retrieved {len(contacts)} contacts")
            return contacts
        except Exception as e:
            logger.error(f"Failed to retrieve contacts: {e}")
            return []

    def get_contact_by_id(self, contact_id: int) -> Contact | None:
        """
        Get a specific contact by ID

        Args:
            contact_id: The contact ID to retrieve

        Returns:
            Optional[Contact]: Contact object if found, None otherwise
        """
        try:
            contact = self.repo.get_contact_by_id(contact_id)
            if contact:
                logger.debug(f"Retrieved contact ID {contact_id}")
            else:
                logger.warning(f"Contact ID {contact_id} not found")
            return contact
        except Exception as e:
            logger.error(f"Failed to retrieve contact ID {contact_id}: {e}")
            return None

    def search_contacts(self, search_term: str) -> list[Contact]:
        """
        Search for contacts by name, phone, email, or address

        Args:
            search_term: Term to search for

        Returns:
            List[Contact]: List of matching contacts
        """
        if not search_term or not search_term.strip():
            logger.warning("Empty search term provided")
            return []

        try:
            contacts = self.repo.search_contacts(search_term.strip())
            logger.debug(f"Search for '{search_term}' found {len(contacts)} contacts")
            return contacts
        except Exception as e:
            logger.error(f"Search failed for '{search_term}': {e}")
            return []

    def fuzzy_search_contacts(self, search_term: str) -> list[Contact]:
        """
        Enhanced search with fuzzy matching and relevance ranking

        Args:
            search_term: Term to search for

        Returns:
            List[Contact]: List of contacts sorted by relevance score
        """
        if not search_term or not search_term.strip():
            return []

        search_term = search_term.lower().strip()
        # For a true fuzzy search, we evaluate against all contacts.
        # This is more accurate for handling typos than a broad SQL LIKE query.
        all_contacts = self.get_all_contacts()

        # Calculate relevance scores and rank results
        ranked_contacts = []
        for contact in all_contacts:
            score = self._calculate_relevance_score(contact, search_term)
            # Set a threshold to filter out very irrelevant results
            if score >= settings.FUZZY_SEARCH_THRESHOLD:
                ranked_contacts.append((score, contact))

        # Sort by relevance score (highest first)
        ranked_contacts.sort(key=lambda x: x[0], reverse=True)

        logger.debug(
            "Fuzzy search for '%s' found %s relevant contacts",
            search_term, len(ranked_contacts)
        )
        return [contact for score, contact in ranked_contacts]

    def _calculate_relevance_score(self, contact: Contact, search_term: str) -> int:
        """
        Calculate a relevance score using fuzzy string matching.

        Args:
            contact: Contact to score
            search_term: Search term to match against

        Returns:
            int: A relevance score from 0 to 100.
        """
        # Use the highest score found across all relevant fields.
        # This is more effective than averaging for finding a strong match in any field.
        max_score = 0

        if contact.name:
            score = fuzz.token_set_ratio(contact.name.lower(), search_term)
            max_score = max(max_score, score)

        if contact.phone:
            score = fuzz.partial_ratio(contact.phone, search_term)
            max_score = max(max_score, score)

        if contact.email:
            score = fuzz.token_set_ratio(contact.email.lower(), search_term)
            max_score = max(max_score, score)

        return max_score

    def update_contact(self, contact_id: int, **kwargs) -> Contact | None:
        """
        Update contact information

        Args:
            contact_id: ID of contact to update
            **kwargs: Field names and values to update

        Returns:
            Contact | None: The updated contact object if successful, None otherwise.
        """
        try:
            # Get existing contact to validate updates
            existing_contact = self.get_contact_by_id(contact_id)
            if not existing_contact:
                logger.warning(f"Cannot update non-existent contact ID {contact_id}")
                return None  # Correctly return None as per type hint

            # Check if there are any actual changes to be made
            if not any(
                hasattr(existing_contact, key)
                and getattr(existing_contact, key) != value
                for key, value in kwargs.items() if hasattr(existing_contact, key)
            ):
                logger.info(f"No changes to apply for contact ID {contact_id}")
                return existing_contact  # Return the existing contact as no update was needed

            try:
                # Use the contact's own update method for validation
                existing_contact.update(**kwargs)

                # Perform the update in the repository
                success = self.repo.update_contact(contact_id, **kwargs)
                if success:
                    logger.info(f"Contact ID {contact_id} updated successfully")
                    # The contact object is already updated in memory, so we can return it.
                    return existing_contact
                return None  # Should not happen if get_contact_by_id worked
            except ValueError:
                # Let validation errors propagate to the API layer to be handled as 422
                raise

        except Exception as e:
            logger.error(f"Error updating contact ID {contact_id}: {e}")
            raise

    def delete_contact(self, contact_id: int) -> bool:
        """
        Delete a contact

        Args:
            contact_id: ID of contact to delete

        Returns:
            bool: True if deletion successful, False otherwise
        """
        try:
            # Add a type check to ensure we don't process a None ID
            if not isinstance(contact_id, int):
                logger.error(f"Invalid contact ID for deletion: {contact_id}")
                return False

            # Verify contact exists before deletion
            contact = self.get_contact_by_id(contact_id)
            if not contact:
                logger.warning(f"Cannot delete non-existent contact ID {contact_id}")
                return False

            success = self.repo.delete_contact(contact_id)
            if success:
                logger.info(
                    f"Contact ID {contact_id} ('{contact.name}') deleted successfully"
                )
            else:
                logger.warning(f"Failed to delete contact ID {contact_id}")

            return success

        except Exception as e:
            logger.error(f"Error deleting contact ID {contact_id}: {e}")
            return False

    def get_contacts_paginated(
        self, page: int = 1, page_size: int = settings.PAGE_SIZE
    ) -> tuple[list[Contact], int]:
        """
        Get contacts with pagination

        Args:
            page: Page number (1-based)
            page_size: Number of contacts per page

        Returns:
            Tuple[List[Contact], int]: (contacts on current page, total contact count)
        """
        try:
            contacts, total = self.repo.get_contacts_paginated(page, page_size)
            logger.debug(
                "Retrieved page %s with %s contacts (total: %s)",
                page, len(contacts), total
            )
            return contacts, total
        except Exception as e:
            logger.error(f"Failed to retrieve paginated contacts: {e}")
            return [], 0

    def get_total_contacts_count(self) -> int:
        """
        Get total number of contacts

        Returns:
            int: Total contact count
        """
        try:
            count = self.repo.get_total_contacts_count()
            logger.debug(f"Total contacts count: {count}")
            return count
        except Exception as e:
            logger.error(f"Failed to get contacts count: {e}")
            return 0

    def validate_contact_data(
        self, name: str, phone: str = "", email: str = "", address: str = ""
    ) -> tuple[bool, str]:
        """
        Validate contact data without creating a contact

        Args:
            name: Contact name
            phone: Contact phone
            email: Contact email
            address: Contact address

        Returns:
            Tuple[bool, str]: (is_valid, error_message)
        """
        try:
            # Try to create a temporary contact for validation
            Contact(name=name, phone=phone, email=email, address=address)
            return True, ""
        except ValueError as e:
            return False, str(e)

    def health_check(self) -> bool:
        """
        Check if the service and database are healthy

        Returns:
            bool: True if service is healthy
        """
        try:
            return self.repo.health_check()
        except Exception as e:
            logger.error(f"Service health check failed: {e}")
            return False


# Convenience function for quick service access
def get_contact_service() -> ContactService:
    """Get a ContactService instance with default configuration"""
    return ContactService(get_contact_repository())


# Example usage and demonstration
if __name__ == "__main__":
    # Demo the contact service
    service = get_contact_service()

    print("=== Contact Service Demo ===")

    # Health check
    if service.health_check():
        print("✅ Service is healthy")
    else:
        print("❌ Service health check failed")
        exit(1)

    # Add some demo contacts
    demo_contacts = [
        ("Alice Johnson", "555-0101", "alice@example.com", "123 Maple St"),
        ("Bob Smith", "555-0102", "bob.smith@company.com", "456 Oak Ave"),
        ("Carol Davis", "555-0103", "carol@test.org", "789 Pine Rd"),
        ("David Wilson", "555-0104", "david@example.com", "321 Elm St"),
    ]

    print("\n=== Adding Demo Contacts ===")
    for name, phone, email, address in demo_contacts:
        try:
            contact = service.add_contact(name, phone, email, address)
            print(f"✅ Added: {contact.name} (ID: {contact.id})")
        except Exception as e:
            print(f"❌ Failed to add {name}: {e}")

    # Display all contacts
    print("\n=== All Contacts ===")
    contacts = service.get_all_contacts()
    for contact in contacts:
        print(f"  {contact.id}: {contact.name} - {contact.phone}")

    # Test search
    print("\n=== Search Test ===")
    search_results = service.search_contacts("example.com")
    print(f"Found {len(search_results)} contacts with 'example.com'")
    for contact in search_results:
        print(f"  {contact.name} - {contact.email}")

    # Test fuzzy search
    print("\n=== Fuzzy Search Test ===")
    fuzzy_results = service.fuzzy_search_contacts("alice")
    print(f"Fuzzy search found {len(fuzzy_results)} contacts for 'alice'")
    for contact in fuzzy_results:
        print(f"  {contact.name}")

    # Test pagination
    print("\n=== Pagination Test ===")
    contacts_page, total = service.get_contacts_paginated(page=1, page_size=2)
    print(f"Page 1: {len(contacts_page)} contacts (Total: {total})")
    for contact in contacts_page:
        print(f"  {contact.name}")

    # Clean up demo contacts
    print("\n=== Cleaning Up ===")
    for contact in service.get_all_contacts():
        if service.delete_contact(contact.id):
            print(f"✅ Deleted: {contact.name}")
        else:
            print(f"❌ Failed to delete: {contact.name}")

    print("\n🎉 Contact Service Demo Completed!")
