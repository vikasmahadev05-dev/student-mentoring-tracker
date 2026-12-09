from datetime import date
from src.core.base_menu import BaseMenu


class ActionItem:
    def __init__(
        self,
        action_id,
        student_id,
        meeting_id,
        description,
        assigned_date,
        due_date,
        follow_up_date,
        status="Pending",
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
        return cls(
            action_id=data["action_id"],
            student_id=data["student_id"],
            meeting_id=data.get("meeting_id"),
            description=data.get("description", ""),
            assigned_date=data.get("assigned_date", str(date.today())),
            due_date=data.get("due_date", ""),
            follow_up_date=data.get("follow_up_date", ""),
            status=data.get("status", "Pending"),
        )

    def is_completed(self):
        return self.status == "Completed"

    def is_pending(self):
        return self.status == "Pending"

    def mark_completed(self):
        if self.is_completed():
            return False
        self.status = "Completed"
        return True

    def update_description(self, new_description):
        self.description = new_description

    def update_due_date(self, new_due_date):
        self.due_date = str(new_due_date)

    def update_follow_up_date(self, new_follow_up_date):
        self.follow_up_date = str(new_follow_up_date)

    def get_timeline_category(self, reference_date=None):
        if self.is_completed():
            return "COMPLETED"

        if not self.follow_up_date:
            return "PENDING"

        today = reference_date or date.today()
        try:
            follow_up = date.fromisoformat(self.follow_up_date)
        except ValueError:
            return "PENDING"

        if follow_up < today:
            return "OVERDUE"
        if follow_up == today:
            return "DUE_TODAY"
        return "UPCOMING"


class ActionManager:
    def __init__(self, store):
        self.store = store

    def create_action(self, student_id, meeting_id, description, due_date, follow_up_date):
        action_id = self.store.generate_action_id()
        assigned_date = str(date.today())
        action = ActionItem(
            action_id=action_id,
            student_id=student_id,
            meeting_id=meeting_id,
            description=description,
            assigned_date=assigned_date,
            due_date=str(due_date),
            follow_up_date=str(follow_up_date),
            status="Pending",
        )
        self.store.actions.append(action)
        return action

    def get_all_actions(self):
        return self.store.actions

    def search_actions_by_student(self, student_id):
        return self.store.get_actions_for_student(student_id)

    def get_action(self, action_id):
        return self.store.find_action(action_id)

    def update_action(self, action_id, field, value):
        action = self.store.find_action(action_id)
        if action is None:
            return False, "\n[!] Action Item Not Found!"

        if field == "description":
            action.update_description(value)
        elif field == "due_date":
            action.update_due_date(value)
        elif field == "follow_up_date":
            action.update_follow_up_date(value)
        else:
            return False, "\n[!] Invalid Choice!"

        return True, "\n[✔] Action Item Updated Successfully!"

    def complete_action(self, action_id):
        action = self.store.find_action(action_id)
        if action is None:
            return False, "\n[!] Action Item Not Found!"

        if not action.mark_completed():
            return False, "\n[!] Action Item is Already Completed!"

        return True, "\n[✔] Action Item Marked as Completed Successfully!"

    def get_pending_actions(self):
        return [a for a in self.store.actions if a.is_pending()]

    def get_completed_actions(self):
        return [a for a in self.store.actions if a.is_completed()]


class ActionMenu(BaseMenu):
    def __init__(self, manager, store):
        super().__init__("ACTION ITEM MANAGEMENT", banner_width=40)
        self.manager = manager
        self.store = store

    def get_menu_items(self):
        return [
            ("Add Action Item", self.handle_create_action),
            ("View All Action Items", self.handle_view_actions),
            ("Search Actions by Student ID", self.handle_search_actions),
            ("Update Action Details", self.handle_update_action),
            ("Mark Action as Completed", self.handle_complete_action),
            ("View Pending Actions", self.handle_view_pending),
            ("View Completed Actions", self.handle_view_completed),
        ]

    def handle_create_action(self):
        self.print_header("ADD ACTION ITEM")
        student_id = self.prompt_non_empty("Enter Student ID: ").upper()
        student = self.store.find_student(student_id)
        if student is not None:
            print(f"Student: {student.name} ({student_id})")
        else:
            print(f"Notice: Student ID '{student_id}' recorded.")

        meeting_id = input("Enter Meeting ID (press Enter if none): ").strip().upper() or None
        description = self.prompt_non_empty("Enter Action Description: ")

        assigned_date = date.today()
        print(f"Assigned Date (Today): {assigned_date}")

        due_date = self.prompt_date("Enter Due Date (YYYY-MM-DD): ", assigned_date)
        follow_up_date = self.prompt_date("Enter Follow-up Date (YYYY-MM-DD): ", assigned_date)

        action = self.manager.create_action(
            student_id=student_id,
            meeting_id=meeting_id,
            description=description,
            due_date=due_date,
            follow_up_date=follow_up_date,
        )

        student_name = self.store.get_student_name(student_id)
        print("\n[✔] Action Item Added Successfully!")
        print(f"    Action ID      : {action.action_id}")
        print(f"    Student        : {student_name} ({student_id})")
        print(f"    Follow-up Date : {action.follow_up_date}")
        print(f"    Status         : {action.status}")

    def handle_view_actions(self):
        all_actions = self.manager.get_all_actions()
        if not all_actions:
            print("\n[!] No Action Items Found!")
            return

        self.print_header("ALL ACTION ITEMS")
        for action in all_actions:
            meeting_str = action.meeting_id or "None (Standalone)"
            print("\nAction ID      :", action.action_id)
            print("Student ID     :", action.student_id)
            print("Meeting ID     :", meeting_str)
            print("Description    :", action.description)
            print("Assigned Date  :", action.assigned_date)
            print("Due Date       :", action.due_date)
            print("Follow-up Date :", action.follow_up_date)
            print("Status         :", action.status)
            self.print_divider()

    def handle_search_actions(self):
        student_id = self.prompt_non_empty("\nEnter Student ID to search: ").upper()
        matches = self.manager.search_actions_by_student(student_id)

        if not matches:
            print(f"\n[!] No Action Items Found for Student: {student_id}")
            return

        print(f"\nAction Items for Student: {student_id}")
        self.print_divider()
        for action in matches:
            print("Action ID      :", action.action_id)
            print("Description    :", action.description)
            print("Due Date       :", action.due_date)
            print("Follow-up Date :", action.follow_up_date)
            print("Status         :", action.status)
            self.print_divider()

    def handle_update_action(self):
        action_id = self.prompt_non_empty("\nEnter Action ID to update (e.g. A101): ").upper()
        action = self.manager.get_action(action_id)

        if action is None:
            print("\n[!] Action Item Not Found!")
            return

        print("\n1. Update Description")
        print("2. Update Due Date")
        print("3. Update Follow-up Date")
        choice = input("Enter your choice (1-3): ").strip()
        assigned_date = date.fromisoformat(action.assigned_date)

        if choice == "1":
            new_desc = self.prompt_non_empty("Enter new description: ")
            _, message = self.manager.update_action(action_id, "description", new_desc)
            print(message)
        elif choice == "2":
            new_due = self.prompt_date("Enter new due date (YYYY-MM-DD): ", assigned_date)
            _, message = self.manager.update_action(action_id, "due_date", new_due)
            print(message)
        elif choice == "3":
            new_follow = self.prompt_date("Enter new follow-up date (YYYY-MM-DD): ", assigned_date)
            _, message = self.manager.update_action(action_id, "follow_up_date", new_follow)
            print(message)
        else:
            print("\n[!] Invalid Choice!")

    def handle_complete_action(self):
        action_id = self.prompt_non_empty("\nEnter Action ID to complete: ").upper()
        _, message = self.manager.complete_action(action_id)
        print(message)

    def handle_view_pending(self):
        self.print_header("PENDING ACTION ITEMS")
        pending = self.manager.get_pending_actions()
        if not pending:
            print("\nNo Pending Action Items Found!")
            return

        for action in pending:
            print("\nAction ID      :", action.action_id)
            print("Student ID     :", action.student_id)
            print("Description    :", action.description)
            print("Due Date       :", action.due_date)
            print("Follow-up Date :", action.follow_up_date)
            self.print_divider()

    def handle_view_completed(self):
        self.print_header("COMPLETED ACTION ITEMS")
        completed = self.manager.get_completed_actions()
        if not completed:
            print("\nNo Completed Action Items Found!")
            return

        for action in completed:
            print("\nAction ID   :", action.action_id)
            print("Student ID  :", action.student_id)
            print("Description :", action.description)
            print("Due Date    :", action.due_date)
            self.print_divider()
