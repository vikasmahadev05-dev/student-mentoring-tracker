"""
Abstract base class for people in the mentoring system (Mentors and Students).
"""

from abc import ABC, abstractmethod


class Person(ABC):
    """Base entity shared by Mentor and Student classes."""

    def __init__(self, person_id, name, department="", contact=""):
        self.id = str(person_id).strip().upper()
        self.name = str(name).strip()
        self.department = str(department).strip().upper()
        self.contact = str(contact).strip()

    @abstractmethod
    def get_role(self):
        """Return the role name, such as 'Mentor' or 'Student'."""

    def display_label(self):
        """Return a readable 'ID - Name' label."""
        return f"{self.id} - {self.name}"

    def to_summary(self):
        """Return a short one-line summary of the person."""
        if self.department:
            return f"[{self.get_role()}] {self.display_label()} ({self.department})"
        return f"[{self.get_role()}] {self.display_label()}"

    def __str__(self):
        return self.display_label()
