"""
Contact model with validation
"""

import re
from dataclasses import dataclass

from config.settings import settings


@dataclass
class Contact:
    """Data class representing a contact with validation"""

    name: str
    phone: str = ""
    email: str = ""
    address: str = ""
    id: int | None = None
    created_at: str | None = None
    updated_at: str | None = None

    def __post_init__(self) -> None:
        """Validate data after initialization"""
        self._validate_name()
        self._validate_phone()
        self._validate_email()
        self._validate_address()

    def _validate_name(self) -> None:
        """Validate contact name"""
        # Validate name is not empty
        if not self.name or len(self.name.strip()) == 0:
            raise ValueError("Name cannot be empty")

        # Clean name
        self.name = self.name.strip()

        # Validate size
        if len(self.name) > settings.MAX_NAME_LENGTH:
            raise ValueError(
                f"Name too long (max {settings.MAX_NAME_LENGTH} characters)"
            )

        # Validate contains alphabetic characters
        if not any(char.isalpha() for char in self.name):
            raise ValueError("Name should contain at least some letters")

    def _validate_phone(self) -> None:
        """Validate phone number format"""
        self.phone = self.phone.strip() if self.phone else ""

        if self.phone:
            # Validate length
            if len(self.phone) > settings.MAX_PHONE_LENGTH:
                raise ValueError(
                    f"Phone number too long (max {settings.MAX_PHONE_LENGTH} characters)"
                )

            # Validate format. For production, consider a more robust library
            # like 'phonenumbers' (pip install phonenumbers).
            if not re.match(settings.PHONE_PATTERN, self.phone):
                raise ValueError("Invalid phone number format")

    def _validate_email(self) -> None:
        """Validate email format and length"""
        self.email = self.email.strip().lower() if self.email else ""

        if self.email:
            # Validate length
            if len(self.email) > settings.MAX_EMAIL_LENGTH:
                raise ValueError(
                    f"Email too long (max {settings.MAX_EMAIL_LENGTH} characters)"
                )

            # Validate format. For production, consider a more robust library
            # like 'email-validator' (pip install email-validator).
            if not re.match(settings.EMAIL_PATTERN, self.email):
                raise ValueError("Invalid email format")

    def _validate_address(self) -> None:
        """Validate address length"""
        self.address = self.address.strip() if self.address else ""

        if self.address and len(self.address) > settings.MAX_ADDRESS_LENGTH:
            raise ValueError(
                f"Address too long (max {settings.MAX_ADDRESS_LENGTH} characters)"
            )

    def __str__(self) -> str:
        """String representation of the contact"""
        return f"Contact(ID: {self.id}, Name: {self.name}, Phone: {self.phone}, Email: {self.email})"

    def __repr__(self) -> str:
        """Detailed representation for debugging"""
        return (
            f"Contact(id={self.id}, name='{self.name}', phone='{self.phone}', "
            f"email='{self.email}', address='{self.address}')"
        )

    def to_dict(self) -> dict:
        """Convert contact to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    def to_tuple(self) -> tuple:
        """Convert contact to tuple for database operations"""
        return (self.name, self.phone, self.email, self.address)

    def update(self, **kwargs) -> bool:
        """Update contact fields with validation using keyword arguments.

        Args:
            **kwargs: Field names and values to update

        Returns:
            bool: True if updates were applied, False if no changes

        Raises:
            ValueError: If validation fails
            TypeError: If invalid field name provided
        """
        allowed_fields = {"name", "phone", "email", "address"}
        changes = {}

        # Validate field names and check for actual changes
        for key, value in kwargs.items():
            if key not in allowed_fields:
                raise TypeError(f"'{key}' is an invalid keyword argument for update()")
            if getattr(self, key) != value:
                changes[key] = value

        # Return early if no changes
        if not changes:
            return False

        # Store original values to revert on validation failure
        original_values = {key: getattr(self, key) for key in changes}

        try:
            # Tentatively apply changes
            for key, value in changes.items():
                setattr(self, key, value)

            # Re-run all validations on the new state
            self.__post_init__()
            return True

        except ValueError as e:
            # Revert changes if validation fails
            for key, value in original_values.items():
                setattr(self, key, value)
            raise ValueError(f"Update failed: {e}")

    @classmethod
    def from_db_row(cls, row: tuple) -> "Contact":
        """Create Contact object from database row with error handling"""
        try:
            return cls(
                id=row[0],
                name=row[1],
                phone=row[2] or "",
                email=row[3] or "",
                address=row[4] or "",
                created_at=row[5] if len(row) > 5 else None,
                updated_at=row[6] if len(row) > 6 else None,
            )
        except (IndexError, TypeError) as e:
            raise ValueError(f"Invalid database row format: {e}")

    def display_info(self) -> str:
        """Get formatted contact information for display"""
        info = [f"Name: {self.name}"]

        if self.phone:
            info.append(f"Phone: {self.phone}")
        if self.email:
            info.append(f"Email: {self.email}")
        if self.address:
            info.append(f"Address: {self.address}")
        if self.id:
            info.append(f"ID: {self.id}")

        return "\n".join(info)
