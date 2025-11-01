"""
Database manager and repository for contact operations using SQLite.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from config.settings import settings
from models.contact import Contact
from utils.logger import setup_logger

logger = setup_logger(__name__)


class Database:
    """Handles database connection, initialization, and session management."""

    def __init__(self, db_name: Path | str = settings.DATABASE_PATH):
        self.db_name = db_name
        try:
            self._ensure_db_directory()
            self._init_database()
        except (IOError, sqlite3.Error) as e:
            logger.error(f"Failed to initialize database at {self.db_name}: {e}")

    def _ensure_db_directory(self) -> None:
        """Ensure the database directory exists"""
        db_path = Path(self.db_name)
        try:
            if not db_path.parent.exists():
                db_path.parent.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created database directory: {db_path.parent}")
        except (IOError, PermissionError) as e:
            logger.error(f"Could not create database directory {db_path.parent}: {e}")
            raise

    @contextmanager
    def get_cursor(self) -> Iterator[sqlite3.Cursor]:
        """Provides a transactional database cursor."""
        conn = None
        try:
            conn = sqlite3.connect(
                self.db_name,
                detect_types=sqlite3.PARSE_DECLTYPES,
                check_same_thread=False,
            )
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            yield cursor
            conn.commit()
            logger.debug("Database transaction committed successfully")
        except sqlite3.Error as e:
            logger.error(f"Database error: {e}")
            if conn:
                conn.rollback()
                logger.debug("Database transaction rolled back")
            raise
        finally:
            if conn:
                conn.close()

    def backup_database(self, backup_path: str) -> bool:
        """Create a backup of the database file."""
        try:
            import shutil

            shutil.copy2(self.db_name, backup_path)
            logger.info(f"Database backed up to {backup_path}")
            return True
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            return False

    def _init_database(self) -> None:
        """Initialize database with tables and indexes for better performance"""
        with self.get_cursor() as cursor:
            # Create contacts table
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            # Add indexes for faster searches
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_contacts_name 
                ON contacts(name)
            """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_contacts_phone 
                ON contacts(phone)
            """
            )
            cursor.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_contacts_email 
                ON contacts(email)
            """
            )

            logger.info("Database initialized successfully with tables and indexes")


class ContactRepository:
    """Repository for all contact-related database operations."""

    def __init__(self, database: Database):
        self.db = database

    def insert_contact(self, contact: Contact) -> int:
        """Insert a new contact and return its ID"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute(
                    """INSERT INTO contacts (name, phone, email, address) VALUES (?, ?, ?, ?)""",
                    (contact.name, contact.phone, contact.email, contact.address),
                )
                contact_id = cursor.lastrowid
                if contact_id is None:
                    # This case should ideally not be reached with a successful insert
                    raise sqlite3.OperationalError(
                        "Failed to retrieve last inserted row ID."
                    )
                logger.info(f"Contact '{contact.name}' inserted with ID {contact_id}")
                return contact_id
        except sqlite3.Error as e:
            logger.error(f"Failed to insert contact '{contact.name}': {e}")
            raise

    def get_all_contacts(self) -> list[Contact]:
        """Retrieve all contacts ordered by name"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, name, phone, email, address, created_at, updated_at 
                    FROM contacts 
                    ORDER BY name
                """
                )
                rows = cursor.fetchall()
                contacts = [Contact.from_db_row(row) for row in rows]
                logger.debug(f"Retrieved {len(contacts)} contacts")
                return contacts
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve contacts: {e}")
            return []

    def get_contact_by_id(self, contact_id: int) -> Contact | None:
        """Retrieve a single contact by ID"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, name, phone, email, address, created_at, updated_at 
                    FROM contacts 
                    WHERE id = ?
                """,
                    (contact_id,),
                )
                row = cursor.fetchone()
                if row:
                    contact = Contact.from_db_row(row)
                    logger.debug(f"Retrieved contact ID {contact_id}")
                    return contact
                logger.warning(f"Contact with ID {contact_id} not found")
                return None
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve contact ID {contact_id}: {e}")
            return None

    def search_contacts(self, search_term: str) -> list[Contact]:
        """Search contacts by name, phone, email, or address"""
        try:
            with self.db.get_cursor() as cursor:
                query = """
                    SELECT id, name, phone, email, address, created_at, updated_at 
                    FROM contacts 
                    WHERE name LIKE ? OR phone LIKE ? OR email LIKE ? OR address LIKE ?
                    ORDER BY name
                """
                pattern = f"%{search_term}%"
                cursor.execute(query, (pattern, pattern, pattern, pattern))
                rows = cursor.fetchall()
                contacts = [Contact.from_db_row(row) for row in rows]
                logger.debug(
                    f"Search for '{search_term}' found {len(contacts)} contacts"
                )
                return contacts
        except sqlite3.Error as e:
            logger.error(f"Search failed for '{search_term}': {e}")
            return []

    def update_contact(self, contact_id: int, **kwargs) -> bool:
        """Update contact fields dynamically with timestamp update"""
        if not kwargs:
            logger.warning("No fields provided for update")
            return False

        allowed_fields = {"name", "phone", "email", "address"}
        updates = []
        values = []

        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                updates.append(f"{field} = ?")
                values.append(value)

        if not updates:
            logger.warning("No valid fields to update")
            return False

        # Add updated_at timestamp and contact_id
        updates.append("updated_at = CURRENT_TIMESTAMP")
        values.append(contact_id)

        query = f"UPDATE contacts SET {', '.join(updates)} WHERE id = ?"

        try:
            with self.db.get_cursor() as cursor:
                cursor.execute(query, values)
                success = cursor.rowcount > 0
                if success:
                    logger.info(f"Contact ID {contact_id} updated successfully")
                else:
                    logger.warning(f"Contact ID {contact_id} not found for update")
                return success
        except sqlite3.Error as e:
            logger.error(f"Failed to update contact ID {contact_id}: {e}")
            return False

    def delete_contact(self, contact_id: int) -> bool:
        """Delete a contact by ID"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
                success = cursor.rowcount > 0
                if success:
                    logger.info(f"Contact ID {contact_id} deleted successfully")
                else:
                    logger.warning(f"Contact ID {contact_id} not found for deletion")
                return success
        except sqlite3.Error as e:
            logger.error(f"Failed to delete contact ID {contact_id}: {e}")
            return False

    def get_contacts_paginated(
        self, page: int = 1, page_size: int = settings.PAGE_SIZE
    ) -> tuple[list[Contact], int]:
        """Get contacts with pagination"""
        if page < 1:
            page = 1
        offset = (page - 1) * page_size

        try:
            with self.db.get_cursor() as cursor:
                # Get contacts for current page
                cursor.execute(
                    """
                    SELECT id, name, phone, email, address, created_at, updated_at 
                    FROM contacts 
                    ORDER BY name 
                    LIMIT ? OFFSET ?
                    """,
                    (page_size, offset),
                )
                rows = cursor.fetchall()
                contacts = [Contact.from_db_row(row) for row in rows]

                # Get total count for pagination info
                cursor.execute("SELECT COUNT(*) FROM contacts")
                total_count = cursor.fetchone()[0]

                logger.debug(
                    "Retrieved page %s with %s contacts, total: %s",
                    page, len(contacts), total_count
                )
                return contacts, total_count
        except sqlite3.Error as e:
            logger.error(f"Failed to retrieve paginated contacts: {e}")
            return [], 0

    def get_total_contacts_count(self) -> int:
        """Get total number of contacts"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM contacts")
                count = cursor.fetchone()[0]
                return count
        except sqlite3.Error as e:
            logger.error(f"Failed to get contacts count: {e}")
            return 0

    def health_check(self) -> bool:
        """Check if database is accessible and healthy"""
        try:
            with self.db.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except sqlite3.Error as e:
            logger.error(f"Database health check failed: {e}")
            return False


# --- Convenience Functions ---

_db_instance = None


def get_contact_repository() -> ContactRepository:
    """Get a singleton instance of the ContactRepository."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(settings.DATABASE_PATH)
    return ContactRepository(_db_instance)
