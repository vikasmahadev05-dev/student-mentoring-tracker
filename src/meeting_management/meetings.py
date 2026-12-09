from datetime import date
from src.core.base_menu import BaseMenu


class Meeting:
    def __init__(
        self,
        meeting_id,
        student_id,
        mentor_id,
        date,
        time="",
        description="",
        notes="",
        status="Scheduled",
    ):
        self.meeting_id = meeting_id
        self.student_id = student_id
        self.mentor_id = mentor_id
        self.date = date
        self.time = time
        self.description = description
        self.notes = notes
        self.status = status

    @classmethod
    def from_dict(cls, data):
        return cls(
            meeting_id=data["meeting_id"],
            student_id=data["student_id"],
            mentor_id=data.get("mentor_id"),
            date=data.get("date", ""),
            time=data.get("time", ""),
            description=data.get("description") or data.get("topic", ""),
            notes=data.get("notes", ""),
            status=data.get("status", "Scheduled"),
        )

    def update_date(self, new_date):
        self.date = new_date

    def update_description(self, new_description):
        self.description = new_description

    def update_notes(self, new_notes):
        self.notes = new_notes

    def mark_completed(self):
        self.status = "Completed"


class MeetingManager:
    def __init__(self, store):
        self.store = store

    def schedule_meeting(self, student_id, mentor_id, date_str, time_str="", description="", notes=""):
        if not mentor_id:
            student = self.store.find_student(student_id)
            if student is not None:
                mentor_id = student.get("mentor_id") if isinstance(student, dict) else getattr(student, "mentor_id", None)

        meeting_id = self.store.generate_meeting_id()
        meeting = Meeting(
            meeting_id=meeting_id,
            student_id=student_id,
            mentor_id=mentor_id,
            date=date_str,
            time=time_str,
            description=description,
            notes=notes,
            status="Scheduled",
        )
        self.store.meetings.append(meeting)
        return meeting

    def get_all_meetings(self):
        return self.store.meetings

    def search_meetings_by_student(self, student_id):
        return self.store.get_meetings_for_student(student_id)

    def get_meeting(self, meeting_id):
        return self.store.find_meeting(meeting_id)

    def update_meeting(self, meeting_id, field, value=None):
        meeting = self.store.find_meeting(meeting_id)
        if meeting is None:
            return False, "Meeting not found!"

        if field == "date":
            meeting.update_date(value)
            return True, "Date updated successfully!"
        if field == "description":
            meeting.update_description(value)
            return True, "Topic updated successfully!"
        if field == "notes":
            meeting.update_notes(value)
            return True, "Notes updated successfully!"
        if field == "completed":
            meeting.mark_completed()
            return True, "Meeting marked as Completed!"
        return False, "Invalid choice!"

    def delete_meeting(self, meeting_id):
        meeting = self.store.find_meeting(meeting_id)
        if meeting is None:
            return False, "Meeting not found!"

        self.store.meetings.remove(meeting)
        return True, "Meeting deleted successfully!"


class MeetingMenu(BaseMenu):
    def __init__(self, manager, store):
        super().__init__("MEETING MANAGEMENT", banner_width=40)
        self.manager = manager
        self.store = store

    def get_menu_items(self):
        return [
            ("Schedule Meeting", self.handle_schedule_meeting),
            ("View All Meetings", self.handle_view_meetings),
            ("Search Meetings by Student ID", self.handle_search_meetings),
            ("Update Meeting", self.handle_update_meeting),
            ("Delete Meeting", self.handle_delete_meeting),
        ]

    def get_valid_meeting_date(self, prompt):
        while True:
            date_str = input(prompt).strip()
            try:
                entered_date = date.fromisoformat(date_str)
                if entered_date < date.today():
                    print("Meeting date cannot be in the past! Please enter today's date or a future date.")
                    continue
                return date_str
            except ValueError:
                print("Invalid date! Enter date in YYYY-MM-DD format.")

    def _print_meeting(self, meeting):
        student_name = self.store.get_student_name(meeting.student_id)
        if student_name != meeting.student_id:
            student_label = f"{student_name} ({meeting.student_id})"
        else:
            student_label = meeting.student_id

        mentor_label = self.store.format_mentor_label(meeting.mentor_id)

        print("Meeting ID :", meeting.meeting_id)
        print("Student    :", student_label)
        print("Mentor     :", mentor_label)
        print("Date       :", meeting.date)
        if meeting.time:
            print("Time       :", meeting.time)
        print("Topic      :", meeting.description)
        if meeting.notes:
            print("Notes      :", meeting.notes)
        print("Status     :", meeting.status)
        print("-" * 25)

    def handle_schedule_meeting(self):
        print("\n--- Schedule Meeting ---")
        student_id = input("Enter Student ID: ").strip().upper()
        if not student_id:
            print("Student ID cannot be empty!")
            return

        student = self.store.find_student(student_id)
        default_mentor = None
        if student is not None:
            student_name = student.get("name") if isinstance(student, dict) else student.name
            default_mentor = student.get("mentor_id") if isinstance(student, dict) else student.mentor_id
            print(f"Student: {student_name} ({student_id})")

        prompt = f"Enter Mentor ID [{default_mentor}]: " if default_mentor else "Enter Mentor ID: "
        mentor_id = input(prompt).strip().upper() or default_mentor

        date_str = self.get_valid_meeting_date("Enter Meeting Date (YYYY-MM-DD): ")
        time_str = input("Enter Meeting Time (e.g. 10:30 AM): ").strip()
        description = input("Enter Meeting Topic / Description: ").strip()
        notes = input("Enter Notes (optional): ").strip()

        meeting = self.manager.schedule_meeting(
            student_id=student_id,
            mentor_id=mentor_id,
            date_str=date_str,
            time_str=time_str,
            description=description,
            notes=notes,
        )
        print("Meeting scheduled successfully!")
        print("Meeting ID:", meeting.meeting_id)

    def handle_view_meetings(self):
        print("\n--- All Meetings ---")
        all_meetings = self.manager.get_all_meetings()
        if not all_meetings:
            print("No meetings found!")
            return

        for meeting in all_meetings:
            self._print_meeting(meeting)

    def handle_search_meetings(self):
        print("\n--- Search Meetings ---")
        student_id = input("Enter Student ID to search: ").strip().upper()
        matches = self.manager.search_meetings_by_student(student_id)

        if not matches:
            print("No meetings found for this Student ID.")
            return

        for meeting in matches:
            self._print_meeting(meeting)

    def handle_update_meeting(self):
        print("\n--- Update Meeting ---")
        meeting_id = input("Enter Meeting ID to update: ").strip().upper()
        if self.manager.get_meeting(meeting_id) is None:
            print("Meeting not found!")
            return

        print("1. Update Date")
        print("2. Update Topic / Description")
        print("3. Update Notes")
        print("4. Mark as Completed")
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            new_date = self.get_valid_meeting_date("Enter new date (YYYY-MM-DD): ")
            _, message = self.manager.update_meeting(meeting_id, "date", new_date)
            print(message)
        elif choice == "2":
            new_description = input("Enter new topic / description: ").strip()
            _, message = self.manager.update_meeting(meeting_id, "description", new_description)
            print(message)
        elif choice == "3":
            new_notes = input("Enter meeting notes: ").strip()
            _, message = self.manager.update_meeting(meeting_id, "notes", new_notes)
            print(message)
        elif choice == "4":
            _, message = self.manager.update_meeting(meeting_id, "completed")
            print(message)
        else:
            print("Invalid choice!")

    def handle_delete_meeting(self):
        print("\n--- Delete Meeting ---")
        meeting_id = input("Enter Meeting ID to delete: ").strip().upper()
        _, message = self.manager.delete_meeting(meeting_id)
        print(message)
