"""
Module 4: Follow-up & Progress Tracking (Phase 2: Object-Oriented)
Author: Vikas Mahadev (Member 4)
Description:
    Tracks overdue tasks, due-today follow-ups, student progress scorecards,
    at-risk students, and the overall cohort summary using basic OOP classes:
    - Composition: ProgressTracker uses MentoringStore
    - Inheritance: ProgressMenu extends BaseMenu
"""

from datetime import date

from src.core.base_menu import BaseMenu
from src.core.store import MentoringStore, _get_field


def get_action_timeline_category(action, reference_date=None):
    """
    Classify an action as COMPLETED, OVERDUE, DUE_TODAY, or UPCOMING.

    Uses ActionItem.get_timeline_category() once Module 3 defines ActionItem,
    and works with Phase 1 dictionary records in the meantime.
    """
    if hasattr(action, "get_timeline_category"):
        if reference_date is not None:
            return action.get_timeline_category(reference_date)
        return action.get_timeline_category()

    if _get_field(action, "status") == "Completed":
        return "COMPLETED"

    today = reference_date or date.today()
    follow_up_str = _get_field(action, "follow_up_date")
    if not follow_up_str:
        return "PENDING"

    follow_up = date.fromisoformat(str(follow_up_str))
    if follow_up < today:
        return "OVERDUE"
    if follow_up == today:
        return "DUE_TODAY"
    return "UPCOMING"


# -------------------------------------------------------------
# Business Logic Class (Composition: MentoringStore)
# -------------------------------------------------------------

class ProgressTracker:
    """Computes follow-up radars, scorecards, at-risk flags, and cohort stats."""

    def __init__(self, store):
        self.store = store

    def summarize_actions(self, action_items):
        """Count total, completed, pending, overdue, due-today tasks and %."""
        total = len(action_items)
        completed = 0
        pending = 0
        overdue = 0
        due_today = 0

        for action in action_items:
            category = get_action_timeline_category(action)
            if category == "COMPLETED":
                completed += 1
            else:
                pending += 1
                if category == "OVERDUE":
                    overdue += 1
                elif category == "DUE_TODAY":
                    due_today += 1

        percentage = (completed / total) * 100 if total > 0 else 0.0
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "overdue": overdue,
            "due_today": due_today,
            "percentage": percentage,
        }

    def get_daily_radar(self):
        """Return (overdue_items_with_days_late, due_today_items)."""
        today = date.today()
        overdue_items = []
        due_today_items = []

        for action in self.store.actions:
            category = get_action_timeline_category(action, today)
            if category == "OVERDUE":
                follow_up = date.fromisoformat(str(_get_field(action, "follow_up_date")))
                days_late = (today - follow_up).days
                overdue_items.append((action, days_late))
            elif category == "DUE_TODAY":
                due_today_items.append(action)

        return overdue_items, due_today_items

    def get_pending_timeline(self):
        """Return pending actions along with category and timeline label."""
        today = date.today()
        timeline = []

        for action in self.store.actions:
            if _get_field(action, "status") != "Pending":
                continue

            category = get_action_timeline_category(action, today)
            follow_up = date.fromisoformat(str(_get_field(action, "follow_up_date")))
            diff = (follow_up - today).days

            if diff < 0:
                timeline_str = f"{abs(diff)} days OVERDUE"
            elif diff == 0:
                timeline_str = "DUE TODAY"
            else:
                timeline_str = f"Due in {diff} day(s)"

            timeline.append((action, category, timeline_str))

        return timeline

    def get_completed_archive(self):
        """Return all completed action items."""
        return [
            action
            for action in self.store.actions
            if _get_field(action, "status") == "Completed"
        ]

    def get_student_scorecard(self, student_id):
        """Build a scorecard dict for one student, or return (None, message)."""
        cleaned_id = str(student_id).strip().upper()
        if not cleaned_id:
            return None, "[!] Student ID cannot be empty."

        student = self.store.find_student(cleaned_id)
        if student is None:
            return None, f"[!] Student ID '{cleaned_id}' does not exist."

        student_actions = self.store.get_actions_for_student(cleaned_id)
        student_name = _get_field(student, "name", cleaned_id)
        if not student_actions:
            return (
                None,
                f"No action items have been assigned yet to {student_name} ({cleaned_id}).",
            )

        stats = self.summarize_actions(student_actions)
        if stats["overdue"] > 0:
            rating = "Needs Attention (Has Overdue Tasks)"
        elif stats["percentage"] >= 75.0:
            rating = "Excellent (On Track)"
        elif stats["percentage"] >= 50.0:
            rating = "Satisfactory (Making Progress)"
        else:
            rating = "Pending Progress (< 50% Completed)"

        mentor_label = self.store.format_mentor_label(_get_field(student, "mentor_id"))
        scorecard = {
            "student": student,
            "mentor_label": mentor_label,
            "stats": stats,
            "performance_rating": rating,
            "actions": student_actions,
        }
        return scorecard, ""

    def get_students_needing_attention(self):
        """Find students with overdue tasks or < 50% completion (with > 1 task)."""
        flagged = []

        for student in self.store.students:
            student_id = _get_field(student, "student_id") or _get_field(student, "id")
            s_actions = self.store.get_actions_for_student(student_id)
            if not s_actions:
                continue

            stats = self.summarize_actions(s_actions)
            has_overdue = stats["overdue"] > 0
            has_low_progress = stats["percentage"] < 50.0 and stats["total"] > 1

            if has_overdue or has_low_progress:
                flagged.append({"student": student, "stats": stats})

        return flagged

    def get_cohort_dashboard(self):
        """Return (total_students, overall_action_stats)."""
        return len(self.store.students), self.summarize_actions(self.store.actions)

    def get_leaderboard(self):
        """Rank students with at least 1 action from highest completion % to lowest."""
        leaderboard = []

        for student in self.store.students:
            student_id = _get_field(student, "student_id") or _get_field(student, "id")
            s_actions = self.store.get_actions_for_student(student_id)
            if not s_actions:
                continue

            stats = self.summarize_actions(s_actions)
            if stats["overdue"] > 0:
                status = "Needs Attention"
            elif stats["percentage"] >= 75.0:
                status = "Excellent"
            elif stats["percentage"] >= 50.0:
                status = "Satisfactory"
            else:
                status = "In Progress"

            leaderboard.append({
                "student": student,
                "stats": stats,
                "status": status,
            })

        leaderboard.sort(key=lambda item: item["stats"]["percentage"], reverse=True)
        for rank, entry in enumerate(leaderboard, start=1):
            entry["rank"] = rank
        return leaderboard


# -------------------------------------------------------------
# CLI Menu Class (Inheritance: BaseMenu, Composition: ProgressTracker)
# -------------------------------------------------------------

class ProgressMenu(BaseMenu):
    """Interactive submenu for Follow-up & Progress Tracking."""

    def __init__(self, tracker, store):
        super().__init__(title="FOLLOW-UP & PROGRESS TRACKING", banner_width=50)
        self.tracker = tracker
        self.store = store

    def get_menu_items(self):
        return [
            ("Daily Follow-up Radar (Due Today & Overdue)", self.handle_daily_radar),
            ("View All Pending Actions by Timeline", self.handle_pending_timeline),
            ("View Completed Actions (Archive)", self.handle_completed_archive),
            ("Student-wise Progress Scorecard", self.handle_student_scorecard),
            ("Flag Students Requiring Attention (At-Risk)", self.handle_at_risk_students),
            ("Overall Cohort Mentoring Dashboard", self.handle_cohort_dashboard),
            ("Student Progress Leaderboard", self.handle_leaderboard),
        ]

    # 1. Daily Follow-up Radar
    def handle_daily_radar(self):
        """Show overdue tasks and tasks due for follow-up today."""
        today = date.today()
        print("\n" + "=" * self.banner_width)
        print("           DAILY FOLLOW-UP RADAR")
        print(f"           Today's Date: {today}")
        print("=" * self.banner_width)

        overdue_items, due_today_items = self.tracker.get_daily_radar()

        print("\n[!] OVERDUE ACTIONS (IMMEDIATE ATTENTION NEEDED):")
        self.print_divider()
        if not overdue_items:
            print("  [✔] None! All actions are on schedule.")
        else:
            for number, (action, days_late) in enumerate(overdue_items, start=1):
                s_id = _get_field(action, "student_id")
                s_name = self.store.get_student_name(s_id)
                print(f"  {number}. [{_get_field(action, 'action_id')}] {s_name} ({s_id})")
                print(f"     Task      : {_get_field(action, 'description')}")
                print(f"     Follow-up : {_get_field(action, 'follow_up_date')} ({days_late} day(s) overdue!)")

        print("\n[★] ACTIONS DUE FOR FOLLOW-UP TODAY:")
        self.print_divider()
        if not due_today_items:
            print("  [i] No actions scheduled for follow-up today.")
        else:
            for number, action in enumerate(due_today_items, start=1):
                s_id = _get_field(action, "student_id")
                s_name = self.store.get_student_name(s_id)
                print(f"  {number}. [{_get_field(action, 'action_id')}] {s_name} ({s_id})")
                print(f"     Task      : {_get_field(action, 'description')}")
                print(f"     Due Date  : {_get_field(action, 'due_date')}")
        print("=" * self.banner_width)

    # 2. Pending Actions Timeline
    def handle_pending_timeline(self):
        """Show all pending actions with days overdue or days remaining."""
        self.print_header("PENDING ACTIONS TIMELINE & DEADLINES")
        timeline = self.tracker.get_pending_timeline()
        if not timeline:
            print("[!] No pending actions found in the system.")
            return

        for number, (action, category, timeline_str) in enumerate(timeline, start=1):
            s_id = _get_field(action, "student_id")
            s_name = self.store.get_student_name(s_id)
            print(f"\nTask #{number} - [{category}]")
            print(f"  Action ID      : {_get_field(action, 'action_id')}")
            print(f"  Student        : {s_name} ({s_id})")
            print(f"  Description    : {_get_field(action, 'description')}")
            print(f"  Follow-up Date : {_get_field(action, 'follow_up_date')} ({timeline_str})")
            self.print_divider()

    # 3. Completed Actions Archive
    def handle_completed_archive(self):
        """Show all completed action items."""
        self.print_header("COMPLETED ACTIONS (ARCHIVE)")
        completed_actions = self.tracker.get_completed_archive()
        if not completed_actions:
            print("[!] No completed actions recorded yet.")
            return

        for number, action in enumerate(completed_actions, start=1):
            s_id = _get_field(action, "student_id")
            s_name = self.store.get_student_name(s_id)
            print(f"\nCompleted #{number} [{_get_field(action, 'action_id')}]")
            print(f"  Student     : {s_name} ({s_id})")
            print(f"  Task        : {_get_field(action, 'description')}")
            print("  Completed   : [✔] Successfully finished")
            self.print_divider()

    # 4. Student-wise Progress Scorecard
    def handle_student_scorecard(self):
        """Show one student's completion percentage and performance status."""
        self.print_header("STUDENT-WISE PROGRESS SCORECARD")
        student_id = input("Enter Student ID (e.g. S101): ").strip().upper()
        scorecard, message = self.tracker.get_student_scorecard(student_id)
        if scorecard is None:
            print(f"\n{message}" if "No action items" in message else message)
            return

        st = scorecard["student"]
        s_id = _get_field(st, "student_id") or _get_field(st, "id")
        s_name = _get_field(st, "name")
        stats = scorecard["stats"]

        self.print_header(f"MENTORING SCORECARD: {str(s_name).upper()}")
        print(f"Student ID         : {s_id}")
        print(f"Department & Year  : {_get_field(st, 'department')} (Year {_get_field(st, 'year')})")
        print(f"Assigned Mentor    : {scorecard['mentor_label']}")
        self.print_divider()
        print(f"Total Assigned     : {stats['total']}")
        print(f"Completed Tasks    : {stats['completed']}")
        print(f"Pending Tasks      : {stats['pending']}")
        print(f"  - Overdue Tasks  : {stats['overdue']}")
        print(f"  - Due Today      : {stats['due_today']}")
        print(f"Overall Progress   : {stats['percentage']:.1f}%")
        print(f"Performance Status : {scorecard['performance_rating']}")
        self.print_divider()
        print("Assigned Actions Breakdown:")
        for action in scorecard["actions"]:
            cat = get_action_timeline_category(action)
            desc = str(_get_field(action, "description", ""))[:30]
            print(f"  [{cat:<9}] {_get_field(action, 'action_id')} - {desc}")
        print("=" * self.banner_width)

    # 5. Flag Students Requiring Attention
    def handle_at_risk_students(self):
        """Display students flagged for mentor follow-up."""
        self.print_header("STUDENTS REQUIRING MENTOR ATTENTION")
        flagged_students = self.tracker.get_students_needing_attention()
        if not flagged_students:
            print("[✔] Excellent! No students currently require urgent intervention.")
            return

        print(f"Found {len(flagged_students)} student(s) requiring mentor follow-up:\n")
        for number, entry in enumerate(flagged_students, start=1):
            st = entry["student"]
            stats = entry["stats"]
            s_id = _get_field(st, "student_id") or _get_field(st, "id")
            print(f"{number}. {_get_field(st, 'name')} ({s_id}) - Dept: {_get_field(st, 'department')}")
            print(f"   • Overdue Tasks   : {stats['overdue']}")
            print(f"   • Progress Rate   : {stats['percentage']:.1f}% ({stats['completed']}/{stats['total']} completed)")
            print(f"   • Recommended     : Contact student via {_get_field(st, 'contact')} to arrange review")
            self.print_divider()

    # 6. Overall Cohort Mentoring Dashboard
    def handle_cohort_dashboard(self):
        """Show total students, tasks, and overall completion percentage."""
        self.print_header("OVERALL COHORT MENTORING DASHBOARD")
        total_students, stats = self.tracker.get_cohort_dashboard()

        print(f"Total Registered Students : {total_students}")
        print(f"Total Action Items Tracked: {stats['total']}")
        self.print_divider()
        print(f"Completed Actions         : {stats['completed']}")
        print(f"Pending Actions           : {stats['pending']}")
        print(f"  • Overdue Actions       : {stats['overdue']} (Needs Follow-up)")
        print(f"  • Due Today             : {stats['due_today']}")
        self.print_divider()
        print(f"Overall Cohort Completion : {stats['percentage']:.1f}%")
        print("=" * self.banner_width)

    # 7. Student Progress Leaderboard
    def handle_leaderboard(self):
        """Rank students from highest completion percentage to lowest."""
        self.print_header("STUDENT PROGRESS LEADERBOARD")
        leaderboard = self.tracker.get_leaderboard()
        if not leaderboard:
            print("[!] No student action items available yet.")
            return

        for entry in leaderboard:
            st = entry["student"]
            stats = entry["stats"]
            s_id = _get_field(st, "student_id") or _get_field(st, "id")
            print(f"  #{entry['rank']} {_get_field(st, 'name')} ({s_id} - {_get_field(st, 'department')})")
            print(
                f"     Progress: {stats['percentage']:.1f}% "
                f"({stats['completed']}/{stats['total']} tasks) - {entry['status']}"
            )
        print("=" * self.banner_width)


# -------------------------------------------------------------
# Compatibility / Standalone Runner
# -------------------------------------------------------------

def progress_menu(store=None):
    """Launch the Follow-up & Progress Tracking submenu."""
    active_store = store
    if active_store is None:
        active_store = MentoringStore()
        active_store.load_sample_data()

    tracker = ProgressTracker(active_store)
    menu = ProgressMenu(tracker, active_store)
    menu.run()


if __name__ == "__main__":
    progress_menu()
