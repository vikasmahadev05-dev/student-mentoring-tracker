
"""
Module 3: Action Item Management
Author: Member 3

Phase 2: Object-Oriented Programming

Description:
    Records tasks agreed upon during mentoring meetings.
    Each action is linked to a student and optionally to a meeting.

Classes:
    1. ActionItem   - Represents an individual action item.
    2. ActionManager - Handles action item business logic.
    3. ActionMenu   - Handles user interaction and menu operations.
"""

from datetime import date

from src.core.base_menu import BaseMenu


# =============================================================
# CLASS 1: ACTION ITEM
# =============================================================

class ActionItem:
    """Represents an individual action item."""

    def __init__(
        self,
        action_id,
        student_id,
        meeting_id,
        description,
        assigned_date,
        due_date,
        follow_up_date,
        status="Pending"
    ):

        self.action_id = action_id
        self.student_id = student_id
        self.meeting_id = meeting_id
        self.description = description
        self.assigned_date = str(assigned_date)
        self.due_date = str(due_date)
        self.follow_up_date = str(follow_up_date)
        self.status = status

    @classmethod
    def from_dict(cls, data):
        """Convert sample data dictionary into an ActionItem object."""

        return cls(
            action_id=data["action_id"],
            student_id=data["student_id"],
            meeting_id=data.get("meeting_id"),
            description=data["description"],
            assigned_date=data["assigned_date"],
            due_date=data["due_date"],
            follow_up_date=data["follow_up_date"],
            status=data.get("status", "Pending")
        )

    def is_completed(self):
        """Check whether the action is completed."""

        return self.status == "Completed"

    def is_pending(self):
        """Check whether the action is pending."""

        return self.status == "Pending"

    def mark_completed(self):
        """Mark the action as completed."""

        if self.is_completed():
            return False

        self.status = "Completed"
        return True

    def update_description(self, new_description):
        """Update action description."""

        if not new_description.strip():
            raise ValueError("Description cannot be empty!")

        self.description = new_description.strip()

    def update_due_date(self, new_due_date):
        """Update due date with validation."""

        assigned = date.fromisoformat(self.assigned_date)

        if isinstance(new_due_date, str):
            new_due_date = date.fromisoformat(new_due_date)

        if new_due_date < assigned:
            raise ValueError(
                "Due date cannot be earlier than assigned date!"
            )

        self.due_date = str(new_due_date)

    def update_follow_up_date(self, new_follow_up_date):
        """Update follow-up date with validation."""

        assigned = date.fromisoformat(self.assigned_date)

        if isinstance(new_follow_up_date, str):
            new_follow_up_date = date.fromisoformat(
                new_follow_up_date
            )

        if new_follow_up_date < assigned:
            raise ValueError(
                "Follow-up date cannot be earlier than assigned date!"
            )

        self.follow_up_date = str(new_follow_up_date)

    def get_timeline_category(self, reference_date=None):
        """
        Identify action timeline category.

        Categories:
            COMPLETED
            OVERDUE
            DUE_TODAY
            UPCOMING
            PENDING
        """

        today = reference_date or date.today()

        if self.is_completed():
            return "COMPLETED"

        try:
            follow_up = date.fromisoformat(self.follow_up_date)
        except (ValueError, TypeError):
            return "PENDING"

        if follow_up < today:
            return "OVERDUE"

        elif follow_up == today:
            return "DUE_TODAY"

        else:
            return "UPCOMING"

    def days_from_follow_up(self, reference_date=None):
        """Return days remaining until follow-up date."""

        today = reference_date or date.today()

        try:
            follow_up = date.fromisoformat(self.follow_up_date)
            return (follow_up - today).days

        except (ValueError, TypeError):
            return None


# =============================================================
# CLASS 2: ACTION MANAGER
# =============================================================

class ActionManager:
    """Handles business logic for action item management."""

    def __init__(self, store):
        self.store = store

    def create_action(
        self,
        student_id,
        meeting_id,
        description,
        due_date,
        follow_up_date
    ):
        """Create and store a new action item."""

        if not description.strip():
            raise ValueError("Description cannot be empty!")

        assigned_date = date.today()

        action = ActionItem(
            action_id=self.store.generate_action_id(),
            student_id=student_id.upper(),
            meeting_id=meeting_id,
            description=description.strip(),
            assigned_date=assigned_date,
            due_date=due_date,
            follow_up_date=follow_up_date,
            status="Pending"
        )

        # Validate dates before adding to store
        action.update_due_date(due_date)
        action.update_follow_up_date(follow_up_date)

        self.store.actions.append(action)

        return action

    def get_all_actions(self):
        """Return all action items."""

        return self.store.actions

    def search_actions_by_student(self, student_id):
        """Return actions belonging to a particular student."""

        return self.store.get_actions_for_student(student_id)

    def get_action(self, action_id):
        """Find an action using Action ID."""

        return self.store.find_action(action_id)

    def update_action(self, action_id, field, value):
        """Update action description or dates."""

        action = self.get_action(action_id)

        if not action:
            return False, "Action Item Not Found!"

        try:
            if field == "description":
                action.update_description(value)

            elif field == "due_date":
                action.update_due_date(value)

            elif field == "follow_up_date":
                action.update_follow_up_date(value)

            else:
                return False, "Invalid update option!"

            return True, "Action Item Updated Successfully!"

        except (ValueError, TypeError):
            return False, "Invalid date or description!"

    def complete_action(self, action_id):
        """Mark an action item as completed."""

        action = self.get_action(action_id)

        if not action:
            return False, "Action Item Not Found!"

        if not action.mark_completed():
            return False, "Action Item is Already Completed!"

        return True, "Action Item Marked as Completed Successfully!"

    def get_pending_actions(self):
        """Return all pending action items."""

        return [
            action for action in self.store.actions
            if action.is_pending()
        ]

    def get_completed_actions(self):
        """Return all completed action items."""

        return [
            action for action in self.store.actions
            if action.is_completed()
        ]

    def get_overdue_actions(self):
        """Return all overdue pending action items."""

        return [
            action for action in self.store.actions
            if action.get_timeline_category() == "OVERDUE"
        ]


# =============================================================
# CLASS 3: ACTION MENU
# =============================================================

class ActionMenu(BaseMenu):
    """Handles user interaction for Action Item Management."""

    def __init__(self, manager, store):

        super().__init__("ACTION ITEM MANAGEMENT", 40)

        self.manager = manager
        self.store = store

    def get_menu_items(self):
        """Return menu options and their handler methods."""

        return [
            ("Add Action Item", self.handle_create_action),
            ("View All Action Items", self.handle_view_actions),
            ("Search Actions by Student ID", self.handle_search_actions),
            ("Update Action Details", self.handle_update_action),
            ("Mark Action as Completed", self.handle_complete_action),
            ("View Pending Actions", self.handle_view_pending),
            ("View Completed Actions", self.handle_view_completed)
        ]

    def _print_action(self, action):
        """Display complete action item details."""

        meeting = action.meeting_id or "None (Standalone)"

        print("\nAction ID      :", action.action_id)
        print("Student ID     :", action.student_id)
        print("Meeting ID     :", meeting)
        print("Description    :", action.description)
        print("Assigned Date  :", action.assigned_date)
        print("Due Date       :", action.due_date)
        print("Follow-up Date :", action.follow_up_date)
        print("Status         :", action.status)

        self.print_divider()

    # ---------------------------------------------------------
    # 1. ADD ACTION ITEM
    # ---------------------------------------------------------

    def handle_create_action(self):

        self.print_header("ADD ACTION ITEM")

        student_id = self.prompt_non_empty(
            "Enter Student ID: "
        ).upper()

        student = self.store.find_student(student_id)

        if student:
            student_name = (
                student["name"] if isinstance(student, dict)
                else student.name
            )
            print(f"Student: {student_name} ({student_id})")

        else:
            print(
                f"Notice: Student ID '{student_id}' recorded."
            )

        meeting_id = input(
            "Enter Meeting ID (press Enter if none): "
        ).strip().upper() or None

        description = self.prompt_non_empty(
            "Enter Action Description: "
        )

        assigned_date = date.today()

        print("Assigned Date (Today):", assigned_date)

        due_date = self.prompt_date(
            "Enter Due Date (YYYY-MM-DD): ",
            assigned_date
        )

        follow_up_date = self.prompt_date(
            "Enter Follow-up Date (YYYY-MM-DD): ",
            assigned_date
        )

        action = self.manager.create_action(
            student_id,
            meeting_id,
            description,
            due_date,
            follow_up_date
        )

        student_name = (
            (student["name"] if isinstance(student, dict) else student.name)
            if student else student_id
        )

        print("\n[✔] Action Item Added Successfully!")
        print("    Action ID      :", action.action_id)
        print("    Student        :", student_name, f"({student_id})")
        print("    Follow-up Date :", action.follow_up_date)
        print("    Status         :", action.status)

    # ---------------------------------------------------------
    # 2. VIEW ALL ACTION ITEMS
    # ---------------------------------------------------------

    def handle_view_actions(self):

        actions = self.manager.get_all_actions()

        if not actions:
            print("\n[!] No Action Items Found!")
            return

        self.print_header("ALL ACTION ITEMS")

        for action in actions:
            self._print_action(action)

    # ---------------------------------------------------------
    # 3. SEARCH ACTIONS BY STUDENT ID
    # ---------------------------------------------------------

    def handle_search_actions(self):

        student_id = self.prompt_non_empty(
            "\nEnter Student ID to search: "
        ).upper()

        actions = self.manager.search_actions_by_student(
            student_id
        )

        if not actions:
            print(
                f"\n[!] No Action Items Found for Student: {student_id}"
            )
            return

        print(f"\nAction Items for Student: {student_id}")
        self.print_divider()

        for action in actions:

            print("Action ID      :", action.action_id)
            print("Description    :", action.description)
            print("Due Date       :", action.due_date)
            print("Follow-up Date :", action.follow_up_date)
            print("Status         :", action.status)

            self.print_divider()

    # ---------------------------------------------------------
    # 4. UPDATE ACTION DETAILS
    # ---------------------------------------------------------

    def handle_update_action(self):

        action_id = self.prompt_non_empty(
            "\nEnter Action ID to update (e.g. A101): "
        ).upper()

        action = self.manager.get_action(action_id)

        if not action:
            print("\n[!] Action Item Not Found!")
            return

        print("\n1. Update Description")
        print("2. Update Due Date")
        print("3. Update Follow-up Date")

        choice = input("Enter your choice (1-3): ").strip()

        if choice == "1":

            value = self.prompt_non_empty(
                "Enter new description: "
            )

            field = "description"

        elif choice == "2":

            assigned_date = date.fromisoformat(
                action.assigned_date
            )

            value = self.prompt_date(
                "Enter new due date (YYYY-MM-DD): ",
                assigned_date
            )

            field = "due_date"

        elif choice == "3":

            assigned_date = date.fromisoformat(
                action.assigned_date
            )

            value = self.prompt_date(
                "Enter new follow-up date (YYYY-MM-DD): ",
                assigned_date
            )

            field = "follow_up_date"

        else:

            print("\n[!] Invalid Choice!")
            return

        success, message = self.manager.update_action(
            action_id,
            field,
            value
        )

        if success:
            print("\n[✔]", message)

        else:
            print("\n[!]", message)

    # ---------------------------------------------------------
    # 5. MARK ACTION AS COMPLETED
    # ---------------------------------------------------------

    def handle_complete_action(self):

        action_id = self.prompt_non_empty(
            "\nEnter Action ID to complete: "
        ).upper()

        success, message = self.manager.complete_action(
            action_id
        )

        if success:
            print("\n[✔]", message)

        else:
            print("\n[!]", message)

    # ---------------------------------------------------------
    # 6. VIEW PENDING ACTIONS
    # ---------------------------------------------------------

    def handle_view_pending(self):

        self.print_header("PENDING ACTION ITEMS")

        actions = self.manager.get_pending_actions()

        if not actions:
            print("\nNo Pending Action Items Found!")
            return

        for action in actions:

            print("\nAction ID      :", action.action_id)
            print("Student ID     :", action.student_id)
            print("Description    :", action.description)
            print("Due Date       :", action.due_date)
            print("Follow-up Date :", action.follow_up_date)

            self.print_divider()

    # ---------------------------------------------------------
    # 7. VIEW COMPLETED ACTIONS
    # ---------------------------------------------------------

    def handle_view_completed(self):

        self.print_header("COMPLETED ACTION ITEMS")

        actions = self.manager.get_completed_actions()

        if not actions:
            print("\nNo Completed Action Items Found!")
            return

        for action in actions:

            print("\nAction ID   :", action.action_id)
            print("Student ID  :", action.student_id)
            print("Description :", action.description)
            print("Due Date    :", action.due_date)

            self.print_divider()
