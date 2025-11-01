import os
import sys

# Add project root to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from models.contact import Contact
from services.contact_service import ContactService, get_contact_service
from utils.logger import get_logger

logger = get_logger("ui.cli")


class ContactCLI:
    """Command-Line Interface for the Contact Management System."""

    def __init__(self):
        self.service: ContactService = get_contact_service()
        self.console = Console()

    def run(self):
        """Start the main application loop."""
        self.console.print(
            Panel(
                "Welcome to the Contact Management System!",
                title="[bold green]CMS[/bold green]",
                expand=False,
            )
        )
        while True:
            self._print_menu()
            choice = Prompt.ask(
                "Enter your choice", choices=["1", "2", "3", "4", "5", "6"], default="6"
            )

            if choice == "1":
                self._add_contact()
            elif choice == "2":
                self._view_all_contacts()
            elif choice == "3":
                self._search_contacts()
            elif choice == "4":
                self._update_contact()
            elif choice == "5":
                self._delete_contact()
            elif choice == "6":
                self.console.print("[bold yellow]Goodbye![/bold yellow]")
                break

    def _print_menu(self):
        """Display the main menu."""
        menu_text = """
1. Add Contact
2. View All Contacts
3. Search Contacts
4. Update Contact
5. Delete Contact
6. Exit
        """
        self.console.print(Panel(menu_text, title="Menu", expand=False))

    def _display_contacts_table(self, contacts: list[Contact]):
        """Display a list of contacts in a formatted table."""
        if not contacts:
            self.console.print("[yellow]No contacts found.[/yellow]")
            return

        table = Table(title="Contacts", show_header=True, header_style="bold magenta")
        table.add_column("#", style="dim", width=4)
        table.add_column("ID", style="dim", width=6)
        table.add_column("Name", style="cyan")
        table.add_column("Phone", style="green")
        table.add_column("Email", style="yellow")
        table.add_column("Address", style="blue")

        for i, contact in enumerate(contacts, 1):
            table.add_row(
                str(i),
                str(contact.id),
                contact.name,
                contact.phone,
                contact.email,
                contact.address,
            )
        self.console.print(table)

    def _add_contact(self):
        """Handle the logic for adding a new contact."""
        self.console.print("\n[bold]-- Add New Contact --[/bold]")
        name = Prompt.ask("Name")
        phone = Prompt.ask("Phone (optional)")
        email = Prompt.ask("Email (optional)")
        address = Prompt.ask("Address (optional)")

        try:
            contact = self.service.add_contact(name, phone, email, address)
            self.console.print(
                f"[bold green]Success![/bold green] Contact '{contact.name}' added with ID {contact.id}."
            )
        except ValueError as e:
            self.console.print(f"[bold red]Error:[/bold red] {e}")
        except Exception as e:
            self.console.print(
                f"[bold red]An unexpected error occurred:[/bold red] {e}"
            )

    def _view_all_contacts(self):
        """Handle the logic for viewing all contacts."""
        self.console.print("\n[bold]-- All Contacts --[/bold]")
        contacts = self.service.get_all_contacts()
        self._display_contacts_table(contacts)

    def _search_contacts(self):
        """Handle the logic for searching contacts."""
        self.console.print("\n[bold]-- Search Contacts --[/bold]")
        query = Prompt.ask("Enter search term (name, email, etc.)")
        if not query.strip():
            self.console.print("[red]Search term cannot be empty.[/red]")
            return

        results = self.service.fuzzy_search_contacts(query)
        self._display_contacts_table(results)

    def _update_contact(self):
        """Handle the logic for updating a contact."""
        self.console.print("\n[bold]-- Update Contact --[/bold]")
        contact_id_str = Prompt.ask("Enter the ID of the contact to update")
        try:
            contact_id = int(contact_id_str)
            existing_contact = self.service.get_contact_by_id(contact_id)
            if not existing_contact:
                self.console.print(
                    f"[red]Contact with ID {contact_id} not found.[/red]"
                )
                return

            self.console.print(
                "Enter new information (leave blank to keep current value):"
            )
            self.console.print(f"Current Name: {existing_contact.name}")
            name = Prompt.ask("New Name", default=existing_contact.name)

            self.console.print(f"Current Phone: {existing_contact.phone}")
            phone = Prompt.ask("New Phone", default=existing_contact.phone)

            self.console.print(f"Current Email: {existing_contact.email}")
            email = Prompt.ask("New Email", default=existing_contact.email)

            self.console.print(f"Current Address: {existing_contact.address}")
            address = Prompt.ask("New Address", default=existing_contact.address)

            update_data = {
                "name": name,
                "phone": phone,
                "email": email,
                "address": address,
            }

            self.service.update_contact(contact_id, **update_data)
            self.console.print(f"[bold green]Success![/bold green] Contact ID {contact_id} updated.")

        except ValueError as e:
            self.console.print(
                f"[bold red]Error:[/bold red] Invalid ID or update data. {e}"
            )
        except Exception as e:
            self.console.print(
                f"[bold red]An unexpected error occurred:[/bold red] {e}"
            )

    def _delete_contact(self):
        """Handle the logic for deleting a contact."""
        self.console.print("\n[bold]-- Delete Contact --[/bold]")
        contact_id_str = Prompt.ask("Enter the ID of the contact to delete")
        try:
            contact_id = int(contact_id_str)
            contact = self.service.get_contact_by_id(contact_id)
            if not contact:
                self.console.print(
                    f"[red]Contact with ID {contact_id} not found.[/red]"
                )
                return

            confirm = Prompt.ask(
                f"Are you sure you want to delete '{contact.name}' (ID: {contact.id})?",
                choices=["y", "n"],
                default="n",
            )

            if confirm.lower() == "y":
                if self.service.delete_contact(contact_id):
                    self.console.print(
                        f"[bold green]Success![/bold green] Contact ID {contact_id} deleted."
                    )
                else:
                    self.console.print("[red]Failed to delete contact.[/red]")
            else:
                self.console.print("Deletion cancelled.")

        except ValueError:
            self.console.print("[red]Invalid ID. Please enter a number.[/red]")


if __name__ == "__main__":
    # You may need to install rich: pip install rich
    cli = ContactCLI()
    cli.run()
