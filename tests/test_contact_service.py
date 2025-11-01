# tests/test_contact_service.py
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

# Add project root to Python path
sys.path.insert(0, os.path.abspath("."))

from database.db_manager import ContactRepository
from models.contact import Contact
from services.contact_service import ContactService, get_contact_service


class TestContactService:
    """Test contact service functionality"""

    @pytest.fixture
    def mock_repo(self) -> MagicMock:
        """Fixture for a mocked ContactRepository."""
        return MagicMock(spec=ContactRepository)

    @pytest.fixture
    def contact_service(self, mock_repo: MagicMock) -> ContactService:
        """Fixture for a ContactService instance with a mocked repository."""
        return ContactService(repository=mock_repo)

    def test_add_contact_success(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test successful contact addition"""
        # Configure mock to return an ID
        mock_repo.insert_contact.return_value = 1

        contact = contact_service.add_contact(
            name="John Doe", phone="123-456-7890", email="john@example.com"
        )

        # Assertions
        assert contact is not None
        assert contact.id == 1
        assert contact.name == "John Doe"

        # Verify that the repository method was called correctly
        mock_repo.insert_contact.assert_called_once()
        call_args = mock_repo.insert_contact.call_args[0][0]
        assert isinstance(call_args, Contact)
        assert call_args.name == "John Doe"

        print("✅ Add contact success")

    def test_add_contact_validation_failure(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test contact addition with invalid data"""
        with pytest.raises(ValueError):
            contact_service.add_contact(name="")  # Empty name

        # Ensure the database was not called
        mock_repo.insert_contact.assert_not_called()

        print("✅ Add contact validation failure")

    def test_get_contact_by_id(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test retrieving contact by ID"""
        # Setup mock
        sample_contact = Contact(id=1, name="Test User", phone="555-1234")
        mock_repo.get_contact_by_id.return_value = sample_contact

        # Retrieve the contact
        retrieved = contact_service.get_contact_by_id(1)

        assert retrieved is not None
        assert retrieved.id == 1
        assert retrieved.name == "Test User"
        mock_repo.get_contact_by_id.assert_called_once_with(1)

        # Test non-existent contact
        mock_repo.get_contact_by_id.return_value = None
        non_existent = contact_service.get_contact_by_id(99999)
        assert non_existent is None

        print("✅ Get contact by ID")

    def test_get_all_contacts(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test retrieving all contacts"""
        # Setup mock
        mock_contacts = [
            Contact(id=1, name="Alice"),
            Contact(id=2, name="Bob"),
        ]
        mock_repo.get_all_contacts.return_value = mock_contacts

        all_contacts = contact_service.get_all_contacts()

        assert len(all_contacts) == 2
        assert all_contacts[0].name == "Alice"
        mock_repo.get_all_contacts.assert_called_once()

        print("✅ Get all contacts")

    def test_search_contacts(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test contact search functionality"""
        # Setup mock
        mock_repo.search_contacts.return_value = [Contact(id=1, name="Alice Johnson")]

        # Search by name
        results = contact_service.search_contacts("Johnson")
        assert len(results) == 1
        mock_repo.search_contacts.assert_called_once_with("Johnson")

        # Search with empty term
        results = contact_service.search_contacts("")
        assert results == []

        print("✅ Search contacts")

    @patch("services.contact_service.fuzz")
    def test_fuzzy_search_contacts(
        self,
        mock_fuzz: MagicMock,
        contact_service: ContactService,
        mock_repo: MagicMock,
    ):
        """Test fuzzy search with relevance ranking and mocked fuzz library."""
        # Setup mock contacts from the repository
        contact1 = Contact(id=1, name="John Smith", email="jsmith@test.com")
        contact2 = Contact(id=2, name="Jane Doe", email="jane.d@test.com")
        contact3 = Contact(id=3, name="J. Smith", phone="555-1234")
        mock_repo.get_all_contacts.return_value = [contact1, contact2, contact3]

        # Mock the behavior of thefuzz library to get predictable scores
        def score_side_effect(s1, s2):
            # Make the mock more general to handle calls for different fields
            if "jon smth" in s2:
                if "john smith" in s1:
                    return 95  # High match
                if "j. smith" in s1:
                    return 80  # Medium match
                if "jane doe" in s1:
                    return 40  # Low match (below threshold)
            return 0

        mock_fuzz.token_set_ratio.side_effect = score_side_effect
        mock_fuzz.partial_ratio.side_effect = (
            score_side_effect  # Also mock partial_ratio
        )

        # Fuzzy search should return ranked results
        results = contact_service.fuzzy_search_contacts("jon smth")

        # Assertions
        assert len(results) == 2
        # Results should be ordered by relevance (highest score first)
        names = [contact.name for contact in results]
        assert names == ["John Smith", "J. Smith"]

        print("✅ Fuzzy search contacts")

    def test_update_contact(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test contact update functionality"""
        # Setup mock
        original_contact = Contact(
            id=1, name="Original Name", email="original@test.com"
        )
        mock_repo.get_contact_by_id.return_value = original_contact
        mock_repo.update_contact.return_value = True

        update_data = {"name": "Updated Name", "email": "updated@test.com"}

        # Update the contact
        updated_contact = contact_service.update_contact(1, **update_data)

        # Assert that the updated contact object is returned
        assert updated_contact is not None
        assert updated_contact.name == "Updated Name"
        assert updated_contact.email == "updated@test.com"

        # Verify the repository was called correctly
        mock_repo.update_contact.assert_called_once_with(1, **update_data)

        # Test update with invalid data
        # It should raise a ValueError, which propagates from the model's validation
        with pytest.raises(ValueError, match="Invalid email format"):
            contact_service.update_contact(1, email="invalid-email")

        print("✅ Update contact")

    def test_delete_contact(
        self, contact_service: ContactService, mock_repo: MagicMock
    ):
        """Test contact deletion"""
        # Setup mock
        contact_to_delete = Contact(id=1, name="To Delete")
        mock_repo.get_contact_by_id.return_value = contact_to_delete
        mock_repo.delete_contact.return_value = True

        # Verify contact exists
        assert contact_service.get_contact_by_id(1) is not None

        # Delete the contact
        success = contact_service.delete_contact(1)
        assert success is True
        mock_repo.delete_contact.assert_called_once_with(1)

        # Test delete non-existent contact
        mock_repo.get_contact_by_id.return_value = None
        success = contact_service.delete_contact(99999)
        assert success is False

        print("✅ Delete contact")

    def test_pagination(self, contact_service: ContactService, mock_repo: MagicMock):
        """Test pagination functionality"""
        # Setup mock
        page_size = 2
        mock_contacts = [Contact(id=1, name="User 1"), Contact(id=2, name="User 2")]
        mock_repo.get_contacts_paginated.return_value = (
            mock_contacts,
            5,
        )  # (contacts, total_count)

        # Get first page
        contacts_page1, total = contact_service.get_contacts_paginated(
            page=1, page_size=page_size
        )
        assert len(contacts_page1) == page_size
        assert total == 5
        mock_repo.get_contacts_paginated.assert_called_once_with(1, page_size)

        print("✅ Pagination")

    def test_validate_contact_data(self, contact_service: ContactService):
        """Test contact data validation"""
        # Valid data
        is_valid, message = contact_service.validate_contact_data(
            "Valid Name", "123-456-7890", "valid@example.com"
        )
        assert is_valid is True
        assert message == ""

        # Invalid data
        is_valid, message = contact_service.validate_contact_data("", "123-456-7890")
        assert is_valid is False
        assert "cannot be empty" in message

        print("✅ Contact data validation")

    def test_health_check(self, contact_service: ContactService, mock_repo: MagicMock):
        """Test service health check"""
        mock_repo.health_check.return_value = True
        assert contact_service.health_check() is True
        mock_repo.health_check.assert_called_once()
        print("✅ Health check")


@patch("services.contact_service.get_contact_repository")
def test_get_contact_service_convenience_function(mock_get_repo: MagicMock):
    """Test the get_contact_service convenience function"""
    service = get_contact_service()
    assert isinstance(service, ContactService)
    # Check that it was called to create the service instance
    mock_get_repo.assert_called_once()

    print("✅ get_contact_service convenience function")
