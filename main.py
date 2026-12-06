"""
Student Mentoring Tracker - Main Application Entry Point
MCA Minor Project - Phase 2: Object-Oriented Programming

Run this file to start the app:
    python main.py
"""

import src.action_management.actions as actions_module
import src.meeting_management.meetings as meetings_module
import src.student_management.students as students_module
from src.core.store import MentoringStore
from src.progress_tracking.progress import ProgressMenu, ProgressTracker


def _get_module_runner(module, manager_name, menu_name, fallback_name, store):
    """
    Use the module's OOP Manager + Menu once implemented, or keep using its
    Phase 1 menu function until that team member finishes refactoring.
    """
    manager_cls = getattr(module, manager_name, None)
    menu_cls = getattr(module, menu_name, None)

    if manager_cls is not None and menu_cls is not None:
        manager = manager_cls(store)
        menu = menu_cls(manager, store)
        return menu.run

    return getattr(module, fallback_name)


class MentoringApp:
    """Main application class connecting the shared store and all 4 modules."""

    def __init__(self):
        self.store = MentoringStore()
        self.store.load_sample_data()

        # Module 4 (Phase 2 OOP)
        self.progress_tracker = ProgressTracker(self.store)
        self.progress_menu = ProgressMenu(self.progress_tracker, self.store)

        # Modules 1-3 (use OOP classes once ready, otherwise Phase 1 menus)
        self.run_student_menu = _get_module_runner(
            students_module,
            "StudentMentorManager",
            "StudentMentorMenu",
            "student_mentor_menu",
            self.store,
        )
        self.run_meeting_menu = _get_module_runner(
            meetings_module,
            "MeetingManager",
            "MeetingMenu",
            "meeting_menu",
            self.store,
        )
        self.run_action_menu = _get_module_runner(
            actions_module,
            "ActionManager",
            "ActionMenu",
            "action_menu",
            self.store,
        )

    def run(self):
        """Main Menu loop calling each module's submenu."""
        while True:
            print("\n" + "=" * 40)
            print("     STUDENT MENTORING TRACKER")
            print("     (Phase 2: Object-Oriented)")
            print("=" * 40)
            print("1. Student & Mentor Management")
            print("2. Meeting Management")
            print("3. Action Item Management")
            print("4. Follow-up & Progress Tracking")
            print("5. Exit Application")
            print("=" * 40)

            choice = input("Enter your choice (1-5): ").strip()

            if choice == "1":
                self.run_student_menu()
            elif choice == "2":
                self.run_meeting_menu()
            elif choice == "3":
                self.run_action_menu()
            elif choice == "4":
                self.progress_menu.run()
            elif choice == "5":
                print("\nThank you for using Student Mentoring Tracker!")
                print("Session ended.")
                break
            else:
                print("[!] Invalid choice! Please select a number from 1 to 5.")


if __name__ == "__main__":
    MentoringApp().run()
