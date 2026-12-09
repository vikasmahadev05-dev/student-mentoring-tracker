from src.core.base_menu import BaseMenu
from src.core.person import Person


class Mentor(Person):
    def __init__(self, mentor_id, name, department="", contact=""):
        super().__init__(mentor_id, name, department, contact)

    @property
    def mentor_id(self):
        return self.id

    @classmethod
    def from_dict(cls, data):
        return cls(
            mentor_id=data["mentor_id"],
            name=data["name"],
            department=data.get("department", ""),
            contact=data.get("contact", ""),
        )

    def get_role(self):
        return "Mentor"

    def short_label(self):
        return f"{self.mentor_id} - {self.name} ({self.department})"


class Student(Person):
    def __init__(self, student_id, name, department="", year=1, contact="", mentor_id=None):
        super().__init__(student_id, name, department, contact)
        self.year = int(year)
        self.mentor_id = mentor_id

    @property
    def student_id(self):
        return self.id

    @classmethod
    def from_dict(cls, data):
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            department=data.get("department", ""),
            year=data.get("year", 1),
            contact=data.get("contact", ""),
            mentor_id=data.get("mentor_id"),
        )

    def get_role(self):
        return "Student"

    def assign_mentor(self, mentor_id):
        self.mentor_id = mentor_id

    def update_profile(self, name=None, department=None, year=None, contact=None):
        if name:
            self.name = name.strip()
        if department:
            self.department = department.strip().upper()
        if year is not None and 1 <= int(year) <= 5:
            self.year = int(year)
        if contact:
            self.contact = contact.strip()


class StudentMentorManager:
    def __init__(self, store):
        self.store = store

    def add_student(self, student_id, name, department, year, contact, mentor_id=None):
        if not student_id:
            return False, "[!] Student ID cannot be empty.", None
        if self.store.find_student(student_id) is not None:
            return False, f"[!] Student ID '{student_id}' already exists!", None
        if not name:
            return False, "[!] Student name cannot be empty.", None

        student = Student(
            student_id=student_id,
            name=name,
            department=department,
            year=year,
            contact=contact,
            mentor_id=mentor_id,
        )
        self.store.students.append(student)
        return True, f"\n[✔] Student '{name}' (ID: {student_id}) added successfully!", student

    def get_all_students(self):
        return self.store.students

    def search_student(self, student_id):
        return self.store.find_student(student_id)

    def update_student(self, student_id, name=None, department=None, year=None, contact=None):
        student = self.store.find_student(student_id)
        if student is None:
            return False, f"[!] No student found with ID: {student_id}"

        student.update_profile(name=name, department=department, year=year, contact=contact)
        return True, "\n[✔] Student details updated successfully!"

    def delete_student(self, student_id):
        student = self.store.find_student(student_id)
        if student is None:
            return False, f"[!] No student found with ID: {student_id}"

        self.store.students.remove(student)
        return True, f"\n[✔] Student record '{student_id}' deleted successfully."

    def add_mentor(self, mentor_id, name, department, contact):
        if not mentor_id:
            return False, "[!] Mentor ID cannot be empty.", None
        if self.store.find_mentor(mentor_id) is not None:
            return False, f"[!] Mentor ID '{mentor_id}' already exists!", None
        if not name:
            return False, "[!] Mentor name cannot be empty.", None

        mentor = Mentor(
            mentor_id=mentor_id,
            name=name,
            department=department,
            contact=contact,
        )
        self.store.mentors.append(mentor)
        return True, f"\n[✔] Mentor '{name}' (ID: {mentor_id}) added successfully!", mentor

    def get_all_mentors(self):
        result = []
        for mentor in self.store.mentors:
            mentees = self.store.get_mentees_for_mentor(mentor.mentor_id)
            result.append((mentor, mentees))
        return result

    def assign_mentor(self, student_id, mentor_id):
        student = self.store.find_student(student_id)
        if student is None:
            return False, f"[!] Student ID '{student_id}' does not exist."

        mentor = self.store.find_mentor(mentor_id)
        if mentor is None:
            return False, f"[!] Mentor ID '{mentor_id}' does not exist."

        student.assign_mentor(mentor_id)
        return True, f"\n[✔] Mentor {mentor.name} ({mentor_id}) successfully assigned to student {student.name} ({student_id})!"


class StudentMentorMenu(BaseMenu):
    def __init__(self, manager, store):
        super().__init__("STUDENT & MENTOR MANAGEMENT", banner_width=40)
        self.manager = manager
        self.store = store

    def get_menu_items(self):
        return [
            ("Add Student", self.handle_add_student),
            ("View All Students", self.handle_view_students),
            ("Search Student", self.handle_search_student),
            ("Update Student Details", self.handle_update_student),
            ("Delete Student", self.handle_delete_student),
            ("Add Mentor", self.handle_add_mentor),
            ("View All Mentors", self.handle_view_mentors),
            ("Assign Mentor to Student", self.handle_assign_mentor),
        ]

    def _print_student_details(self, student, indent=""):
        mentor_info = self.store.format_mentor_label(student.mentor_id)
        print(f"{indent}Student ID      : {student.student_id}")
        print(f"{indent}Name            : {student.name}")
        print(f"{indent}Department      : {student.department}")
        print(f"{indent}Year of Study   : Year {student.year}")
        print(f"{indent}Contact         : {student.contact}")
        print(f"{indent}Assigned Mentor : {mentor_info}")
        print("-" * 40)

    def _print_available_mentors(self):
        print("\nAvailable Mentors:")
        for mentor in self.store.mentors:
            print(f"  {mentor.short_label()}")

    def handle_add_student(self):
        self.print_header("ADD STUDENT RECORD")
        student_id = input("Enter Student ID (e.g. S104): ").strip().upper()
        if not student_id:
            print("[!] Student ID cannot be empty.")
            return
        if self.store.find_student(student_id) is not None:
            print(f"[!] Student ID '{student_id}' already exists!")
            return

        name = input("Enter Student Name: ").strip()
        if not name:
            print("[!] Student name cannot be empty.")
            return

        department = input("Enter Department (e.g. MCA, BCA): ").strip().upper()
        year = self.prompt_year()
        contact = input("Enter Contact Number: ").strip()

        mentor_id = None
        if self.store.mentors:
            self._print_available_mentors()
            if input("Assign a mentor now? (y/n): ").strip().lower() == "y":
                chosen_mentor = input("Enter Mentor ID: ").strip().upper()
                if self.store.find_mentor(chosen_mentor) is not None:
                    mentor_id = chosen_mentor
                    print(f"[✔] Assigned to Mentor {mentor_id}.")
                else:
                    print("[!] Mentor ID not found. Student registered without mentor.")

        _, message, _ = self.manager.add_student(student_id, name, department, year, contact, mentor_id)
        print(message)

    def handle_view_students(self):
        self.print_header("LIST OF ALL STUDENTS")
        all_students = self.manager.get_all_students()
        if not all_students:
            print("[!] No students registered yet.")
            return

        for idx, student in enumerate(all_students, start=1):
            print(f"\nStudent #{idx}")
            self._print_student_details(student, indent="  ")

    def handle_search_student(self):
        self.print_header("SEARCH STUDENT")
        student_id = input("Enter Student ID to search: ").strip().upper()
        student = self.manager.search_student(student_id)
        if student is None:
            print(f"[!] No student found with ID: {student_id}")
            return

        print("\n" + "-" * 40)
        self._print_student_details(student)

    def handle_update_student(self):
        self.print_header("UPDATE STUDENT DETAILS")
        student_id = input("Enter Student ID to update: ").strip().upper()
        student = self.manager.search_student(student_id)
        if student is None:
            print(f"[!] No student found with ID: {student_id}")
            return

        print(f"\nUpdating details for {student.name} ({student_id}).")
        print("Press Enter without typing to keep current value.")

        new_name = input(f"New Name [{student.name}]: ").strip()
        new_dept = input(f"New Department [{student.department}]: ").strip().upper()
        new_year_input = input(f"New Year (1-5) [{student.year}]: ").strip()
        new_year = int(new_year_input) if new_year_input.isdigit() and 1 <= int(new_year_input) <= 5 else None
        new_contact = input(f"New Contact [{student.contact}]: ").strip()

        _, message = self.manager.update_student(
            student_id,
            name=new_name or None,
            department=new_dept or None,
            year=new_year,
            contact=new_contact or None,
        )
        print(message)

    def handle_delete_student(self):
        self.print_header("DELETE STUDENT")
        student_id = input("Enter Student ID to delete: ").strip().upper()
        student = self.manager.search_student(student_id)
        if student is None:
            print(f"[!] No student found with ID: {student_id}")
            return

        print(f"\nStudent Found: {student.name} (ID: {student.student_id})")
        confirm = input("Are you sure you want to delete this student? (y/n): ").strip().lower()
        if confirm == "y":
            _, message = self.manager.delete_student(student_id)
            print(message)
        else:
            print("\nDeletion cancelled.")

    def handle_add_mentor(self):
        self.print_header("ADD MENTOR RECORD")
        mentor_id = input("Enter Mentor ID (e.g. M103): ").strip().upper()
        if not mentor_id:
            print("[!] Mentor ID cannot be empty.")
            return
        if self.store.find_mentor(mentor_id) is not None:
            print(f"[!] Mentor ID '{mentor_id}' already exists!")
            return

        name = input("Enter Mentor Name: ").strip()
        if not name:
            print("[!] Mentor name cannot be empty.")
            return

        department = input("Enter Department: ").strip().upper()
        contact = input("Enter Contact Number: ").strip()
        _, message, _ = self.manager.add_mentor(mentor_id, name, department, contact)
        print(message)

    def handle_view_mentors(self):
        self.print_header("LIST OF ALL MENTORS")
        mentor_pairs = self.manager.get_all_mentors()
        if not mentor_pairs:
            print("[!] No mentors registered yet.")
            return

        for idx, (mentor, mentees) in enumerate(mentor_pairs, start=1):
            mentee_names = [s.name for s in mentees]
            mentee_str = ", ".join(mentee_names) if mentee_names else "None assigned"
            print(f"\nMentor #{idx}")
            print(f"  Mentor ID   : {mentor.mentor_id}")
            print(f"  Name        : {mentor.name}")
            print(f"  Department  : {mentor.department}")
            print(f"  Contact     : {mentor.contact}")
            print(f"  Mentees     : {mentee_str}")
            print("-" * 40)

    def handle_assign_mentor(self):
        self.print_header("ASSIGN MENTOR TO STUDENT")
        student_id = input("Enter Student ID: ").strip().upper()
        student = self.manager.search_student(student_id)
        if student is None:
            print(f"[!] Student ID '{student_id}' does not exist.")
            return

        print(f"Selected Student: {student.name} (Current Mentor: {student.mentor_id or 'None'})")
        self._print_available_mentors()
        mentor_id = input("Enter Mentor ID to assign: ").strip().upper()
        _, message = self.manager.assign_mentor(student_id, mentor_id)
        print(message)
