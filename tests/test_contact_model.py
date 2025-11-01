import os
import sys

import pytest

from config.settings import settings
from models.contact import Contact


# Fixture for a valid contact to be reused across tests
@pytest.fixture
def valid_contact_data():
    return {
        "name": "John Doe",
        "phone": "123-456-7890",
        "email": "john.doe@example.com",
        "address": "123 Main St, Anytown",
    }


@pytest.fixture
def valid_contact(valid_contact_data):
    return Contact(**valid_contact_data)


class TestContactModel:

    def test_contact_creation_valid(self, valid_contact_data):
        """Test that a contact can be created with valid data."""
        contact = Contact(**valid_contact_data)
        assert contact.name == "John Doe"
        assert contact.phone == "123-456-7890"
        assert contact.email == "john.doe@example.com"
        assert contact.address == "123 Main St, Anytown"
        assert contact.id is None

    # --- Name Validation Tests ---
    def test_contact_creation_invalid_name_empty(self):
        """Test that an empty name raises a ValueError."""
        with pytest.raises(ValueError, match="Name cannot be empty"):
            Contact(name="", phone="123", email="a@b.com", address="addr")

    def test_contact_creation_invalid_name_whitespace(self):
        """Test that a name with only whitespace raises a ValueError."""
        with pytest.raises(ValueError, match="Name cannot be empty"):
            Contact(name="   ", phone="123", email="a@b.com", address="addr")

    def test_contact_creation_invalid_name_too_long(self):
        """Test that a name exceeding MAX_NAME_LENGTH raises a ValueError."""
        long_name = "A" * (settings.MAX_NAME_LENGTH + 1)
        with pytest.raises(
            ValueError,
            match=f"Name too long \\(max {settings.MAX_NAME_LENGTH} characters\\)",
        ):
            Contact(name=long_name, phone="123", email="a@b.com", address="addr")

    def test_contact_creation_invalid_name_no_alpha(self):
        """Test that a name without any alphabetic characters raises a ValueError."""
        with pytest.raises(
            ValueError, match="Name should contain at least some letters"
        ):
            Contact(name="12345", phone="123", email="a@b.com", address="addr")

    # --- Phone Validation Tests ---
    def test_contact_creation_invalid_phone_too_long(self):
        """Test that a phone number exceeding MAX_PHONE_LENGTH raises a ValueError."""
        long_phone = "1" * (settings.MAX_PHONE_LENGTH + 1)
        with pytest.raises(
            ValueError,
            match=f"Phone number too long \\(max {settings.MAX_PHONE_LENGTH} characters\\)",
        ):
            Contact(name="Test", phone=long_phone, email="a@b.com", address="addr")

    def test_contact_creation_invalid_phone_format(self):
        """Test that an invalid phone number format raises a ValueError."""
        with pytest.raises(ValueError, match="Invalid phone number format"):
            Contact(name="Test", phone="abc-def", email="a@b.com", address="addr")

    def test_contact_creation_valid_phone_empty(self):
        """Test that an empty phone number is valid."""
        contact = Contact(name="Test", phone="", email="a@b.com", address="addr")
        assert contact.phone == ""

    # --- Email Validation Tests ---
    def test_contact_creation_invalid_email_too_long(self):
        """Test that an email exceeding MAX_EMAIL_LENGTH raises a ValueError."""
        long_email = (
            "a" * (settings.MAX_EMAIL_LENGTH - 10) + "@example.com"
        )  # Ensure domain fits
        long_email = (
            "a" * (settings.MAX_EMAIL_LENGTH - len("@example.com") + 1) + "@example.com"
        )
        with pytest.raises(
            ValueError,
            match=f"Email too long \\(max {settings.MAX_EMAIL_LENGTH} characters\\)",
        ):
            Contact(name="Test", phone="123-456-7890", email=long_email, address="addr")

    def test_contact_creation_invalid_email_format(self):
        """Test that an invalid email format raises a ValueError."""
        with pytest.raises(ValueError, match="Invalid email format"):
            Contact(
                name="Test", phone="123-456-7890", email="invalid-email", address="addr"
            )

    def test_contact_creation_valid_email_empty(self):
        """Test that an empty email is valid."""
        contact = Contact(name="Test", phone="123-456-7890", email="", address="addr")
        assert contact.email == ""

    # --- Address Validation Tests ---
    def test_contact_creation_invalid_address_too_long(self):
        """Test that an address exceeding MAX_ADDRESS_LENGTH raises a ValueError."""
        long_address = "A" * (settings.MAX_ADDRESS_LENGTH + 1)
        with pytest.raises(
            ValueError,
            match=f"Address too long \\(max {settings.MAX_ADDRESS_LENGTH} characters\\)",
        ):
            Contact(
                name="Test", phone="123-456-7890", email="a@b.com", address=long_address
            )

    def test_contact_creation_valid_address_empty(self):
        """Test that an empty address is valid."""
        contact = Contact(
            name="Test", phone="123-456-7890", email="a@b.com", address=""
        )
        assert contact.address == ""

    # --- Update Method Tests ---
    def test_update_single_field_valid(self, valid_contact):
        """Test updating a single field with valid data."""
        assert valid_contact.update(name="Jane Doe") is True
        assert valid_contact.name == "Jane Doe"
        assert valid_contact.phone == "123-456-7890"  # Other fields unchanged

    def test_update_multiple_fields_valid(self, valid_contact):
        """Test updating multiple fields with valid data."""
        assert (
            valid_contact.update(phone="987-654-3210", email="jane.doe@example.com")
            is True
        )
        assert valid_contact.phone == "987-654-3210"
        assert valid_contact.email == "jane.doe@example.com"

    def test_update_no_changes(self, valid_contact):
        """Test that update returns False if no changes are made."""
        assert valid_contact.update(name="John Doe") is False
        assert valid_contact.name == "John Doe"  # No actual change

    def test_update_invalid_data_raises_error(self, valid_contact):
        """Test that updating with invalid data raises a ValueError and does not change the contact."""
        original_name = valid_contact.name
        with pytest.raises(ValueError, match="Update failed: Name cannot be empty"):
            valid_contact.update(name="   ")
        assert valid_contact.name == original_name  # Ensure no change occurred

    def test_update_invalid_field_raises_type_error(self, valid_contact):
        """Test that attempting to update an invalid field raises a TypeError."""
        with pytest.raises(
            TypeError,
            match="'invalid_field' is an invalid keyword argument for update()",
        ):
            valid_contact.update(invalid_field="some_value")
