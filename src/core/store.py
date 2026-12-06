"""
Central data store holding mentors, students, meetings, and action items.
"""


def _get_field(record, field, default=None):
    """Read a field whether record is a class object or a Phase 1 dictionary."""
    if isinstance(record, dict):
        return record.get(field, default)
    return getattr(record, field, default)


def _convert_records(raw_items, model_cls):
    """Convert raw seed dictionaries to objects if model_cls is ready."""
    if model_cls is not None:
        if hasattr(model_cls, "from_dict"):
            return [model_cls.from_dict(item) for item in raw_items]
        return [model_cls(**item) for item in raw_items]
    # Keep shared Phase 1 list while teammates finish refactoring their modules
    return raw_items


class MentoringStore:
    """Single shared store used across all four modules via composition."""

    def __init__(self):
        self.mentors = []
        self.students = []
        self.meetings = []
        self.actions = []

    def load_sample_data(
        self,
        mentor_cls=None,
        student_cls=None,
        meeting_cls=None,
        action_cls=None,
    ):
        """Load initial records from data.sample_data into the store."""
        from data.sample_data import actions, meetings, mentors, students
        import src.action_management.actions as actions_mod
        import src.meeting_management.meetings as meetings_mod
        import src.student_management.students as students_mod

        resolved_mentor = mentor_cls or getattr(students_mod, "Mentor", None)
        resolved_student = student_cls or getattr(students_mod, "Student", None)
        resolved_meeting = meeting_cls or getattr(meetings_mod, "Meeting", None)
        resolved_action = action_cls or getattr(actions_mod, "ActionItem", None)

        self.mentors = _convert_records(mentors, resolved_mentor)
        self.students = _convert_records(students, resolved_student)
        self.meetings = _convert_records(meetings, resolved_meeting)
        self.actions = _convert_records(actions, resolved_action)

    # -------------------------------------------------------------
    # Lookup Methods
    # -------------------------------------------------------------

    def _find_by_id(self, collection, primary_key, target_id, fallback_key=None):
        if not target_id:
            return None
        cleaned = str(target_id).strip().upper()
        for item in collection:
            item_id = _get_field(item, primary_key)
            if item_id is None and fallback_key:
                item_id = _get_field(item, fallback_key)
            if item_id is not None and str(item_id).strip().upper() == cleaned:
                return item
        return None

    def find_mentor(self, mentor_id):
        """Find a mentor by mentor_id, or return None."""
        return self._find_by_id(self.mentors, "mentor_id", mentor_id, fallback_key="id")

    def find_student(self, student_id):
        """Find a student by student_id, or return None."""
        return self._find_by_id(self.students, "student_id", student_id, fallback_key="id")

    def find_meeting(self, meeting_id):
        """Find a meeting by meeting_id, or return None."""
        return self._find_by_id(self.meetings, "meeting_id", meeting_id)

    def find_action(self, action_id):
        """Find an action item by action_id, or return None."""
        return self._find_by_id(self.actions, "action_id", action_id)

    # -------------------------------------------------------------
    # Cross-Module Helper Methods
    # -------------------------------------------------------------

    def get_student_name(self, student_id):
        """Return the student's name if found, otherwise return student_id."""
        student = self.find_student(student_id)
        if student is not None:
            return str(_get_field(student, "name", student_id))
        return student_id

    def format_mentor_label(self, mentor_id):
        """Return 'Not Assigned' or '<mentor_id> - <mentor_name>'."""
        if not mentor_id:
            return "Not Assigned"
        mentor = self.find_mentor(mentor_id)
        if mentor is not None:
            return f"{mentor_id} - {_get_field(mentor, 'name', mentor_id)}"
        return mentor_id

    def get_meetings_for_student(self, student_id):
        """Return all meetings belonging to student_id."""
        cleaned = str(student_id).strip().upper()
        return [
            m
            for m in self.meetings
            if str(_get_field(m, "student_id", "")).strip().upper() == cleaned
        ]

    def get_actions_for_student(self, student_id):
        """Return all action items belonging to student_id."""
        cleaned = str(student_id).strip().upper()
        return [
            a
            for a in self.actions
            if str(_get_field(a, "student_id", "")).strip().upper() == cleaned
        ]

    def get_mentees_for_mentor(self, mentor_id):
        """Return all students assigned to mentor_id."""
        cleaned = str(mentor_id).strip().upper()
        return [
            s
            for s in self.students
            if (_get_field(s, "mentor_id") or "").strip().upper() == cleaned
        ]

    # -------------------------------------------------------------
    # ID Generators
    # -------------------------------------------------------------

    def generate_meeting_id(self):
        """Generate a unique Meeting ID like MT101, MT102, etc."""
        num = len(self.meetings) + 101
        while self.find_meeting(f"MT{num}") is not None:
            num += 1
        return f"MT{num}"

    def generate_action_id(self):
        """Generate a unique Action ID like A101, A102, etc."""
        num = len(self.actions) + 101
        while self.find_action(f"A{num}") is not None:
            num += 1
        return f"A{num}"
