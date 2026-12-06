"""
Core OOP Foundation for Student Mentoring Tracker (Phase 2).

Provides shared base classes and the centralized in-memory data store
used across all four feature modules.
"""

from src.core.base_menu import BaseMenu
from src.core.person import Person
from src.core.store import MentoringStore

__all__ = ["Person", "MentoringStore", "BaseMenu"]
