"""
Abstract base menu class shared by all four module menus.
"""

from abc import ABC, abstractmethod
from datetime import date


class BaseMenu(ABC):
    """Provides a common CLI menu loop, banner printing, and input helpers."""

    def __init__(self, title, banner_width=40):
        self.title = title
        self.banner_width = banner_width

    def print_header(self, text=None):
        """Print a centered heading between '=' lines."""
        heading = text if text is not None else self.title
        print("\n" + "=" * self.banner_width)
        print(heading.center(self.banner_width))
        print("=" * self.banner_width)

    def print_divider(self, char="-"):
        """Print a simple separator line."""
        print(char * self.banner_width)

    @abstractmethod
    def get_menu_items(self):
        """Return a list of (label, handler_method) pairs for the menu."""

    def run(self):
        """Run the submenu loop until the user selects Back to Main Menu."""
        while True:
            items = self.get_menu_items()
            back_option = len(items) + 1

            self.print_header()
            for index, (label, _) in enumerate(items, start=1):
                print(f"{index}. {label}")
            print(f"{back_option}. Back to Main Menu")
            print("=" * self.banner_width)

            choice = input(f"Enter your choice (1-{back_option}): ").strip()

            if choice == str(back_option):
                print("\nReturning to Main Menu...")
                break

            if choice.isdigit() and 1 <= int(choice) <= len(items):
                _, handler = items[int(choice) - 1]
                handler()
            else:
                print(f"[!] Invalid choice! Please select 1 to {back_option}.")

    def prompt_non_empty(self, message):
        """Keep asking until the user enters a non-empty value."""
        while True:
            value = input(message).strip()
            if value:
                return value
            print("Input cannot be empty! Please try again.")

    def prompt_date(self, message, minimum_date=None):
        """Keep asking until a valid YYYY-MM-DD date (>= minimum_date) is entered."""
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        while True:
            date_input = input(message).strip()
            parts = date_input.split("-")
            if (
                len(parts) == 3
                and len(parts[0]) == 4
                and len(parts[1]) == 2
                and len(parts[2]) == 2
                and all(p.isdigit() for p in parts)
            ):
                year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                if 1 <= month <= 12:
                    max_day = days_in_month[month - 1]
                    is_leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
                    if month == 2 and is_leap:
                        max_day = 29
                    if 1 <= day <= max_day:
                        valid_date = date(year, month, day)
                        if minimum_date is not None and valid_date < minimum_date:
                            print("Date cannot be earlier than assigned date!")
                            continue
                        return valid_date
            print("Invalid date! Enter date in YYYY-MM-DD format.")

    def prompt_year(self, message="Enter Year of Study (1-5): ", default=None):
        """Keep asking until the user enters a year between 1 and 5."""
        while True:
            year_input = input(message).strip()
            if not year_input and default is not None:
                return default
            if year_input.isdigit() and 1 <= int(year_input) <= 5:
                return int(year_input)
            print("[!] Invalid year. Enter a number between 1 and 5.")
