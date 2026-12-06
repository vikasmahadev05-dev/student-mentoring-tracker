# Phase 2: Object-Oriented Refactoring Blueprint
**Project:** Student Mentoring Tracker (MCA Minor Project)  
**Scope:** Full-project OOP architecture covering `main.py`, `data/sample_data.py`, and **all 4 team modules** (`student_management`, `meeting_management`, `action_management`, `progress_tracking`).  
**Goal:** Refactor the working Phase 1 procedural codebase into classes with clear responsibilities using **inheritance** and **composition**, while preserving the exact existing workflow, business rules, validations, and menu operations.

---

## 1. Phase 1 Analysis: What Exists Today & What OOP Fixes

### Current Procedural Architecture
In Phase 1, the codebase is organized into 4 feature modules plus a shared data module and entry point:
- [main.py](main.py) — Runs `main_menu()` and dispatches directly to 4 procedural submenu functions.
- [sample_data.py](data/sample_data.py) — Holds 4 global lists of raw dictionaries (`mentors`, `students`, `meetings`, `actions`) seeded with relative dates.
- [students.py](src/student_management/students.py) (Module 1 – Member 1) — CRUD for students & mentors + mentor assignment + `student_mentor_menu()`.
- [meetings.py](src/meeting_management/meetings.py) (Module 2 – Member 2) — Scheduling, viewing, searching, updating, deleting meetings + `meeting_menu()`.
- [actions.py](src/action_management/actions.py) (Module 3 – Member 3) — Creating, viewing, searching, updating, completing, filtering action items + `action_menu()`.
- [progress.py](src/progress_tracking/progress.py) (Module 4 – Member 4) — Daily radar, pending timeline, archive, student scorecard, at-risk flagging, cohort dashboard, leaderboard + `progress_menu()`.

### Key Structural Pain Points in Phase 1
1. **Duplicated Lookup Helpers Across All 4 Modules:**
   - `get_student_by_id` ([students.py](src/student_management/students.py#L20-L25)), `find_student` ([meetings.py](src/meeting_management/meetings.py#L20-L25)), `find_student` ([actions.py](src/action_management/actions.py#L36-L41)), and `get_student` ([progress.py](src/progress_tracking/progress.py#L17-L22)) all implement the exact same loop.
   - `get_mentor_by_id` ([students.py](src/student_management/students.py#L12-L17)) and `find_mentor` ([meetings.py](src/meeting_management/meetings.py#L28-L33)) duplicate mentor lookup.
2. **Mixed Concerns (Data + Business Logic + Console I/O):**
   - Almost every function mixes `input()` prompts, validation, dictionary mutation, and `print()` formatting in one function.
3. **Raw Dictionaries Instead of Domain Entities:**
   - Field validity (e.g., `year` in `1..5`, `status` transitions, timeline classification, `days_overdue`) is scattered across modules instead of living on the entity that owns the data.
4. **Global Mutable State:**
   - Modules import global lists directly from `data.sample_data`, making isolated testing or multiple instances impossible.
5. **Minor Phase 1 Drift to Reconcile Cleanly:**
   - `actions.py` defines `get_overdue_actions()` ([actions.py](src/action_management/actions.py#L228-L249)), which is not hooked into `action_menu()` because overdue tracking moved into `progress.py`.
   - `meetings.py` includes defensive `.get("topic")` and `.get("mentor_name")` fallbacks in `print_meeting()` ([meetings.py](src/meeting_management/meetings.py#L54-L56)) for older dict shapes; entity classes eliminate schema drift.

---

## 2. Target OOP Architecture (4-Layer Design)

To keep responsibilities crisp and preserve team module boundaries, split the system into **four clean layers**:

1. **Entities / Domain Models** — Pure Python objects representing `Person`, `Mentor`, `Student`, `Meeting`, and `ActionItem` (plus `ProgressSummary` / `StudentScorecard` value objects if desired). They hold state, invariants, and entity-level behavior (`mark_completed()`, `get_timeline_category()`, `days_until_follow_up()`), with **zero `input()`/`print()` calls**.
2. **Shared Store (`MentoringStore`)** — Replaces raw global lists with an object-oriented in-memory repository holding typed collections (`mentors`, `students`, `meetings`, `actions`), centralized lookup/ID generation (`find_student`, `find_mentor`, `find_meeting`, `find_action`, `generate_meeting_id`, `generate_action_id`), and loading from `sample_data.py`.
3. **Module Managers / Services** — One service class per module (`StudentMentorManager`, `MeetingManager`, `ActionManager`, `ProgressTracker`). Each **composes** `MentoringStore` and implements the business operations without mixing raw menu loops.
4. **CLI Menus (`BaseMenu` + Submenus) & App Controller (`MentoringApp`)** — Handle `input()` prompts, input validation helpers, and formatted `print()` output by delegating business operations to their composed Manager.

### Class Diagram (Inheritance & Composition)

```mermaid
classDiagram
    class Person {
        <<abstract>>
        +str id
        +str name
        +str department
        +str contact
        +get_role() str*
        +to_summary() str
    }

    class Mentor {
        +get_role() str
        +get_mentees(students) list~Student~
    }

    class Student {
        +int year
        +str mentor_id
        +assign_mentor(mentor_id)
        +update_details(name, department, year, contact)
        +get_role() str
    }

    class Meeting {
        +str meeting_id
        +str student_id
        +str mentor_id
        +str date
        +str time
        +str description
        +str notes
        +str status
        +mark_completed()
        +update_date(new_date)
        +update_description(new_desc)
        +update_notes(new_notes)
    }

    class ActionItem {
        +str action_id
        +str student_id
        +str meeting_id
        +str description
        +str assigned_date
        +str due_date
        +str follow_up_date
        +str status
        +mark_completed()
        +is_completed() bool
        +is_pending() bool
        +get_timeline_category(today) str
        +days_from_follow_up(today) int
    }

    class MentoringStore {
        +list~Mentor~ mentors
        +list~Student~ students
        +list~Meeting~ meetings
        +list~ActionItem~ actions
        +load_sample_data()
        +find_student(student_id) Student
        +find_mentor(mentor_id) Mentor
        +find_meeting(meeting_id) Meeting
        +find_action(action_id) ActionItem
    }

    class BaseMenu {
        <<abstract>>
        +str title
        +int width
        +run()
        +get_options() dict*
        +prompt_non_empty(msg) str
        +prompt_date(msg, min_date) date
    }

    class MentoringApp {
        +MentoringStore store
        +StudentMentorMenu student_menu
        +MeetingMenu meeting_menu
        +ActionMenu action_menu
        +ProgressMenu progress_menu
        +run()
    }

    Person <|-- Mentor : Inheritance
    Person <|-- Student : Inheritance
    MentoringStore o-- Mentor : Composition
    MentoringStore o-- Student : Composition
    MentoringStore o-- Meeting : Composition
    MentoringStore o-- ActionItem : Composition

    BaseMenu <|-- StudentMentorMenu : Inheritance
    BaseMenu <|-- MeetingMenu : Inheritance
    BaseMenu <|-- ActionMenu : Inheritance
    BaseMenu <|-- ProgressMenu : Inheritance

    MentoringApp *-- MentoringStore : Composition
    MentoringApp *-- StudentMentorMenu : Composition
    MentoringApp *-- MeetingMenu : Composition
    MentoringApp *-- ActionMenu : Composition
    MentoringApp *-- ProgressMenu : Composition
```

### Where Inheritance vs. Composition Fits (and Why)

| Relationship | Design Choice | Justification |
| :--- | :--- | :--- |
| `Mentor` & `Student` extend `Person` | **Inheritance (IS-A)** | Both are people with `id`, `name`, `department`, and `contact`. A `Person` abstract base class enforces shared attributes, validation (`name` non-empty), and polymorphic `get_role()` / summary behavior, while `Student` adds `year` and `mentor_id`. |
| `StudentMentorMenu`, `MeetingMenu`, `ActionMenu`, `ProgressMenu` extend `BaseMenu` | **Inheritance (IS-A)** | All 4 submenus share the exact same `while True` menu loop, banner formatting, choice validation, "Back to Main Menu" exit flow, and shared input helpers (`prompt_non_empty`, `prompt_date`). |
| `MentoringStore` holds `Mentor`, `Student`, `Meeting`, `ActionItem` | **Composition (HAS-A)** | The data store is a container/aggregator of independent domain objects, not a subtype of them. |
| Managers compose `MentoringStore` | **Composition (HAS-A)** | `MeetingManager`, `ActionManager`, `ProgressTracker`, and `StudentMentorManager` all share the single `MentoringStore` instance injected via `__init__(self, store)`. |
| Menus compose Managers | **Composition (HAS-A)** | Keeps UI (`input`/`print`) decoupled from business logic (`StudentMentorMenu` holds a `StudentMentorManager`, etc.). |
| `Student` ↔ `Mentor`, `Meeting` ↔ `Student`/`Mentor`, `ActionItem` ↔ `Student`/`Meeting` | **Association / Reference by ID (or object lookup via Store)** | Retaining `student_id`, `mentor_id`, and `meeting_id` (plus helper methods on the store/managers) preserves exact compatibility with `sample_data.py` and makes future JSON/DB persistence effortless. |

> [!TIP]
> **Why NOT force inheritance between `Meeting` and `ActionItem`?**  
> Although both have an ID and description, a `Meeting` is an event with `time`, `notes`, and `Scheduled/Completed` status, whereas an `ActionItem` is a deadline-tracked task with `assigned_date`, `due_date`, `follow_up_date`, and `Pending/Completed` status. Keeping them as distinct classes composed inside `MentoringStore` avoids fragile base classes.

---

## 3. Proposed Package & File Structure

Each team member keeps ownership of their existing package under `src/`, while shared base classes and the repository live in a small `src/core/` (or `src/models/`) package:

```text
student-mentoring-tracker/
├── main.py                              # Creates MentoringApp and calls app.run()
├── data/
│   └── sample_data.py                   # Seed dictionaries + SampleDataLoader (or consumed by MentoringStore)
└── src/
    ├── core/                            # Shared OOP foundation (used by all 4 modules)
    │   ├── person.py                    # Person (ABC) base class
    │   ├── store.py                     # MentoringStore (central repository & lookups)
    │   └── base_menu.py                 # BaseMenu (ABC) + shared CLI input/formatting helpers
    ├── student_management/              # Module 1 (Member 1 - Vikas S)
    │   └── students.py                  # Mentor, Student, StudentMentorManager, StudentMentorMenu
    ├── meeting_management/              # Module 2 (Member 2)
    │   └── meetings.py                  # Meeting, MeetingManager, MeetingMenu
    ├── action_management/               # Module 3 (Member 3)
    │   └── actions.py                   # ActionItem, ActionManager, ActionMenu
    └── progress_tracking/               # Module 4 (Member 4 - Vikas Mahadev)
        └── progress.py                  # ProgressTracker, ProgressMenu (+ optional Scorecard/Stats models)
```

*(Note: If you prefer keeping each module strictly self-contained in its existing `.py` file, the exact same classes work without splitting files—only `src/core/` is added for shared `Person`, `MentoringStore`, and `BaseMenu`.)*

---

## 4. Detailed Module-by-Module Blueprint

### A. Shared Foundation: `data/sample_data.py` & `src/core/`

#### 1. `data/sample_data.py`
- **Role in Phase 2:** Remains the **seed dataset** (keeping the exact same 4 mentors `M101–M104`, 6 students `S101–S106`, 5 meetings `MT101–MT105`, and 10 actions `A101–A110` with relative dates).
- **Change:** Instead of modules mutating these raw lists directly, `MentoringStore.load_from_sample_data()` reads these lists on startup and converts each dict into `Mentor`, `Student`, `Meeting`, and `ActionItem` instances (using `@classmethod def from_dict(cls, data)` on each model class).

#### 2. `src/core/person.py` — `Person(ABC)`
- **Responsibility:** Base entity for all human participants in the mentoring system.
- **Attributes:**
  - `id: str` (stored cleanly or exposed via `mentor_id` / `student_id` properties on subclasses for readability)
  - `name: str`
  - `department: str`
  - `contact: str`
- **Methods:**
  - `@abstractmethod get_role(self) -> str`
  - `display_label(self) -> str` (e.g., `f"{self.id} - {self.name}"`)
  - `__str__(self) -> str`

#### 3. `src/core/store.py` — `MentoringStore`
- **Responsibility:** Single source of truth for all in-memory records, replacing duplicated `find_*` / `get_*` helpers across all 4 modules.
- **Attributes (Composition):**
  - `mentors: list[Mentor]`
  - `students: list[Student]`
  - `meetings: list[Meeting]`
  - `actions: list[ActionItem]`
- **Methods:**
  - `load_sample_data()` — Instantiates objects from `data/sample_data.py`
  - `find_mentor(mentor_id: str) -> Mentor | None`
  - `find_student(student_id: str) -> Student | None`
  - `find_meeting(meeting_id: str) -> Meeting | None`
  - `find_action(action_id: str) -> ActionItem | None`
  - `get_student_name(student_id: str) -> str` — Returns `student.name` or falls back to `student_id`
  - `format_mentor_label(mentor_id: str | None) -> str` — Returns `"Not Assigned"` or `"{id} - {name}"`
  - `get_meetings_for_student(student_id: str) -> list[Meeting]`
  - `get_actions_for_student(student_id: str) -> list[ActionItem]`
  - `get_mentees_for_mentor(mentor_id: str) -> list[Student]`
  - `generate_meeting_id() -> str` — Preserves `MT{len + 101}` uniqueness loop
  - `generate_action_id() -> str` — Preserves `A{len + 101}` uniqueness loop

#### 4. `src/core/base_menu.py` — `BaseMenu(ABC)`
- **Responsibility:** Standardizes CLI submenu loops, banners, choice dispatching, and validated user prompts.
- **Attributes:**
  - `title: str`
  - `banner_width: int` (40 for Modules 1–3, 50 for Module 4 to preserve exact Phase 1 styling)
- **Methods:**
  - `print_header(text: str)`
  - `run()` — Standard `while True` loop printing options, reading `choice`, calling handler, and breaking on Back/Exit.
  - `@abstractmethod get_menu_items(self) -> list[tuple[str, Callable]]`
  - `prompt_non_empty(message: str) -> str` (replaces `get_valid_input` in `actions.py`)
  - `prompt_date(message: str, minimum_date: date | None = None) -> date` (replaces `get_valid_date` in `actions.py`)
  - `prompt_year(message: str, default: int | None = None) -> int` (shared `1..5` check from `students.py`)

---

### B. Module 1: Student & Mentor Management (`src/student_management/students.py`)
**Owner:** Vikas S (Member 1)

#### Classes to Create
1. **`Mentor(Person)`** *(Inherits `Person`)*
   - **Attributes:** inherits `id` (aliased via `@property def mentor_id`), `name`, `department`, `contact`
   - **Methods:**
     - `from_dict(cls, data: dict) -> Mentor`
     - `get_role() -> str` (returns `"Mentor"`)
     - `short_label() -> str` (e.g., `M101 - Dr. Kumar (MCA)`)

2. **`Student(Person)`** *(Inherits `Person`)*
   - **Attributes:** inherits `id` (aliased via `@property def student_id`), `name`, `department`, `contact`; adds `year: int` (`1–5`) and `mentor_id: str | None`
   - **Methods:**
     - `from_dict(cls, data: dict) -> Student`
     - `get_role() -> str` (returns `"Student"`)
     - `assign_mentor(mentor_id: str | None)`
     - `update_profile(name=None, department=None, year=None, contact=None)` — Applies non-empty updates and validates `1 <= year <= 5`

3. **`StudentMentorManager`** *(Composes `MentoringStore`)*
   - **Attributes:** `store: MentoringStore`
   - **Methods (Pure Business Logic — returns status/objects, no `input()`):**
     - `add_student(student_id, name, department, year, contact, mentor_id=None) -> tuple[bool, str, Student | None]`
     - `get_all_students() -> list[Student]`
     - `search_student(student_id) -> Student | None`
     - `update_student(student_id, name=None, department=None, year=None, contact=None) -> tuple[bool, str]`
     - `delete_student(student_id) -> tuple[bool, str]`
     - `add_mentor(mentor_id, name, department, contact) -> tuple[bool, str, Mentor | None]`
     - `get_all_mentors() -> list[tuple[Mentor, list[Student]]]`
     - `assign_mentor(student_id, mentor_id) -> tuple[bool, str]`

4. **`StudentMentorMenu(BaseMenu)`** *(Inherits `BaseMenu`, Composes `StudentMentorManager` & `MentoringStore`)*
   - **Methods (Console I/O & Formatting):**
     - `handle_add_student()`, `handle_view_students()`, `handle_search_student()`, `handle_update_student()`, `handle_delete_student()`, `handle_add_mentor()`, `handle_view_mentors()`, `handle_assign_mentor()`
     - Helper: `_print_student_details(student, indent="")`, `_print_available_mentors()`

#### Phase 1 → Phase 2 Mapping (Module 1)

| Phase 1 Function | Phase 2 Class & Method | Behavior Preserved |
| :--- | :--- | :--- |
| `get_mentor_by_id` / `get_student_by_id` | `MentoringStore.find_mentor` / `find_student` | Centralized lookup |
| `format_mentor_info` | `MentoringStore.format_mentor_label` | Returns `"Not Assigned"` or `"M101 - Dr. Kumar"` |
| `print_student_details` / `print_available_mentors` | `StudentMentorMenu._print_student_details` / `_print_available_mentors` | Exact same console layout |
| `add_student()` | `StudentMentorMenu.handle_add_student()` → `StudentMentorManager.add_student()` | Duplicate ID check, year 1–5 loop, optional mentor assign |
| `view_students()` | `StudentMentorMenu.handle_view_students()` → `StudentMentorManager.get_all_students()` | Numbered list or empty warning |
| `search_student()` | `StudentMentorMenu.handle_search_student()` → `StudentMentorManager.search_student()` | Lookup by uppercased `student_id` |
| `update_student()` | `StudentMentorMenu.handle_update_student()` → `Student.update_profile()` | Press Enter to keep existing field |
| `delete_student()` | `StudentMentorMenu.handle_delete_student()` → `StudentMentorManager.delete_student()` | `(y/n)` confirmation prompt before removal |
| `add_mentor()` | `StudentMentorMenu.handle_add_mentor()` → `StudentMentorManager.add_mentor()` | Unique `mentor_id` & non-empty `name` |
| `view_mentors()` | `StudentMentorMenu.handle_view_mentors()` → `StudentMentorManager.get_all_mentors()` | Lists mentor + resolved mentees or `"None assigned"` |
| `assign_mentor()` | `StudentMentorMenu.handle_assign_mentor()` → `StudentMentorManager.assign_mentor()` | Validates both student & mentor exist |
| `student_mentor_menu()` | `StudentMentorMenu.run()` | Options 1–9 identical |

---

### C. Module 2: Meeting Management (`src/meeting_management/meetings.py`)
**Owner:** Member 2

#### Classes to Create
1. **`Meeting`** *(Entity Class)*
   - **Attributes:** `meeting_id: str`, `student_id: str`, `mentor_id: str | None`, `date: str`, `time: str`, `description: str`, `notes: str`, `status: str` (default `"Scheduled"`)
   - **Methods:**
     - `from_dict(cls, data: dict) -> Meeting` (handles legacy `"topic"` fallback into `description`)
     - `update_date(new_date: str)`
     - `update_description(new_description: str)`
     - `update_notes(new_notes: str)`
     - `mark_completed()` (sets `status = "Completed"`)

2. **`MeetingManager`** *(Composes `MentoringStore`)*
   - **Attributes:** `store: MentoringStore`
   - **Methods:**
     - `schedule_meeting(student_id, mentor_id, date_str, time_str, description, notes="") -> Meeting` (auto-generates `MT...` ID via `store.generate_meeting_id()`, defaults `mentor_id` to student's assigned mentor if omitted)
     - `get_all_meetings() -> list[Meeting]`
     - `search_meetings_by_student(student_id: str) -> list[Meeting]`
     - `get_meeting(meeting_id: str) -> Meeting | None`
     - `update_meeting(meeting_id: str, field: str, value: str | None = None) -> tuple[bool, str]` (supports date, description, notes, or mark completed)
     - `delete_meeting(meeting_id: str) -> tuple[bool, str]`

3. **`MeetingMenu(BaseMenu)`** *(Inherits `BaseMenu`, Composes `MeetingManager` & `MentoringStore`)*
   - **Methods:**
     - `handle_schedule_meeting()`, `handle_view_meetings()`, `handle_search_meetings()`, `handle_update_meeting()`, `handle_delete_meeting()`
     - Helper: `_print_meeting(meeting: Meeting)` (resolves student & mentor names from `self.store`)

#### Phase 1 → Phase 2 Mapping (Module 2)

| Phase 1 Function | Phase 2 Class & Method | Behavior Preserved |
| :--- | :--- | :--- |
| `find_meeting` / `find_student` / `find_mentor` | `MentoringStore.find_meeting` / `find_student` / `find_mentor` | Centralized lookup |
| `generate_meeting_id()` | `MentoringStore.generate_meeting_id()` | `MT101`, `MT102`, ... unique sequence |
| `print_meeting(meeting)` | `MeetingMenu._print_meeting(meeting)` | Displays student label, mentor label, optional time/notes |
| `schedule_meeting()` | `MeetingMenu.handle_schedule_meeting()` → `MeetingManager.schedule_meeting()` | Non-empty `student_id`, suggests assigned `mentor_id`, creates `"Scheduled"` meeting |
| `view_meetings()` | `MeetingMenu.handle_view_meetings()` → `MeetingManager.get_all_meetings()` | Prints all meetings or `"No meetings found!"` |
| `search_meetings()` | `MeetingMenu.handle_search_meetings()` → `MeetingManager.search_meetings_by_student()` | Filters by `student_id` |
| `update_meeting()` | `MeetingMenu.handle_update_meeting()` → `MeetingManager.update_meeting()` | Sub-options 1–4 (Date, Topic, Notes, Mark Completed) |
| `delete_meeting()` | `MeetingMenu.handle_delete_meeting()` → `MeetingManager.delete_meeting()` | Deletes by `meeting_id` |
| `meeting_menu()` | `MeetingMenu.run()` | Options 1–6 identical |

---

### D. Module 3: Action Item Management (`src/action_management/actions.py`)
**Owner:** Member 3

#### Classes to Create
1. **`ActionItem`** *(Entity Class)*
   - **Attributes:** `action_id: str`, `student_id: str`, `meeting_id: str | None`, `description: str`, `assigned_date: str`, `due_date: str`, `follow_up_date: str`, `status: str` (default `"Pending"`)
   - **Methods:**
     - `from_dict(cls, data: dict) -> ActionItem`
     - `is_completed() -> bool`
     - `is_pending() -> bool`
     - `mark_completed() -> bool` (returns `False` if already completed, else sets `"Completed"` and returns `True`)
     - `update_description(new_description: str)`
     - `update_due_date(new_due_date: date)` (validates `>= assigned_date`)
     - `update_follow_up_date(new_follow_up_date: date)` (validates `>= assigned_date`)
     - `get_timeline_category(reference_date: date | None = None) -> str` — Single authoritative implementation returning `'COMPLETED'`, `'OVERDUE'`, `'DUE_TODAY'`, `'UPCOMING'`, or `'PENDING'`
     - `days_from_follow_up(reference_date: date | None = None) -> int | None` — Returns `(follow_up - today).days`

2. **`ActionManager`** *(Composes `MentoringStore`)*
   - **Attributes:** `store: MentoringStore`
   - **Methods:**
     - `create_action(student_id, meeting_id, description, due_date, follow_up_date) -> ActionItem` (sets `assigned_date = str(date.today())`, `status = "Pending"`, generates `A...` ID)
     - `get_all_actions() -> list[ActionItem]`
     - `search_actions_by_student(student_id: str) -> list[ActionItem]`
     - `get_action(action_id: str) -> ActionItem | None`
     - `update_action(action_id: str, field: str, value) -> tuple[bool, str]`
     - `complete_action(action_id: str) -> tuple[bool, str]` (preserves "already completed" check)
     - `get_pending_actions() -> list[ActionItem]`
     - `get_completed_actions() -> list[ActionItem]`
     - `get_overdue_actions() -> list[ActionItem]` (cleanly exposes Module 3's overdue query via `ActionItem.get_timeline_category() == "OVERDUE"`)

3. **`ActionMenu(BaseMenu)`** *(Inherits `BaseMenu`, Composes `ActionManager` & `MentoringStore`)*
   - **Methods:**
     - `handle_create_action()`, `handle_view_actions()`, `handle_search_actions()`, `handle_update_action()`, `handle_complete_action()`, `handle_view_pending()`, `handle_view_completed()`

#### Phase 1 → Phase 2 Mapping (Module 3)

| Phase 1 Function | Phase 2 Class & Method | Behavior Preserved |
| :--- | :--- | :--- |
| `get_valid_input` / `get_valid_date` | `BaseMenu.prompt_non_empty` / `BaseMenu.prompt_date` | Reused across modules; enforces `YYYY-MM-DD` and `>= assigned_date` |
| `find_student` / `find_action` / `generate_action_id` | `MentoringStore.find_student` / `find_action` / `generate_action_id` | Centralized lookup & `A101+` ID generation |
| `create_action()` | `ActionMenu.handle_create_action()` → `ActionManager.create_action()` | Optional `meeting_id`, prints student name or notice, `assigned_date = today` |
| `view_actions()` | `ActionMenu.handle_view_actions()` → `ActionManager.get_all_actions()` | Shows `"None (Standalone)"` when `meeting_id` is `None` |
| `search_actions()` | `ActionMenu.handle_search_actions()` → `ActionManager.search_actions_by_student()` | Filters by `student_id` |
| `update_action()` | `ActionMenu.handle_update_action()` → `ActionManager.update_action()` | Sub-options 1–3 (Description, Due Date, Follow-up Date) |
| `complete_action()` | `ActionMenu.handle_complete_action()` → `ActionManager.complete_action()` | Prevents re-completing completed items |
| `view_pending_actions()` / `view_completed_actions()` | `ActionMenu.handle_view_pending()` / `handle_view_completed()` | Filters by `status` |
| `get_overdue_actions()` | `ActionManager.get_overdue_actions()` | Available on manager (and optionally exposed in menu or shared with Module 4) |
| `action_menu()` | `ActionMenu.run()` | Options 1–8 identical |

---

### E. Module 4: Follow-up & Progress Tracking (`src/progress_tracking/progress.py`)
**Owner:** Vikas Mahadev (Member 4)

> [!NOTE]
> Module 4 is the analytics and reporting layer of the system. In Phase 2, **business calculations** (categorization, stats aggregation, performance ratings, at-risk detection, and leaderboard sorting) move into `ProgressTracker` (using `ActionItem.get_timeline_category()`), while **presentation** stays in `ProgressMenu`.

#### Classes to Create
1. **Optional Value/Data Classes (or Typed Dictionaries):**
   - `ActionStats` (`total`, `completed`, `pending`, `overdue`, `due_today`, `percentage`)
   - `StudentScorecard` (`student`, `mentor_label`, `stats`, `performance_rating`, `actions`)
   - `AtRiskEntry` (`student`, `stats`)
   - `LeaderboardEntry` (`rank`, `student`, `stats`, `status`)

2. **`ProgressTracker`** *(Composes `MentoringStore`)*
   - **Attributes:** `store: MentoringStore`
   - **Methods:**
     - `summarize_actions(action_items: list[ActionItem]) -> ActionStats` — Computes counts and completion `%` using `action.get_timeline_category()`
     - `get_daily_radar() -> tuple[list[tuple[ActionItem, int]], list[ActionItem]]` — Returns `(overdue_with_days_late, due_today_items)`
     - `get_pending_timeline() -> list[tuple[ActionItem, str, str]]` — Returns pending actions with `category` and timeline label (`"X days OVERDUE"`, `"DUE TODAY"`, `"Due in X day(s)"`, or `"Date unavailable"`)
     - `get_completed_archive() -> list[ActionItem]`
     - `get_student_scorecard(student_id: str) -> tuple[StudentScorecard | None, str]` — Preserves exact rating thresholds:
       - `overdue > 0` → `"Needs Attention (Has Overdue Tasks)"`
       - `percentage >= 75.0` → `"Excellent (On Track)"`
       - `percentage >= 50.0` → `"Satisfactory (Making Progress)"`
       - else → `"Pending Progress (< 50% Completed)"`
     - `get_students_needing_attention() -> list[AtRiskEntry]` — Preserves exact rule: `len(s_actions) > 0` AND (`overdue > 0` OR (`percentage < 50.0 and total > 1`))
     - `get_cohort_dashboard() -> tuple[int, ActionStats]` — Returns `(len(store.students), summarize_actions(store.actions))`
     - `get_leaderboard() -> list[LeaderboardEntry]` — Includes students with `>= 1` action, sorted descending by `percentage`, with exact status labels (`"Needs Attention"`, `"Excellent"`, `"Satisfactory"`, `"In Progress"`)

3. **`ProgressMenu(BaseMenu)`** *(Inherits `BaseMenu`, Composes `ProgressTracker` & `MentoringStore`)*
   - **Attributes:** `banner_width = 50` (matching Phase 1's 50-char dividers)
   - **Methods:**
     - `handle_daily_radar()`
     - `handle_pending_timeline()`
     - `handle_completed_archive()`
     - `handle_student_scorecard()`
     - `handle_at_risk_students()`
     - `handle_cohort_dashboard()`
     - `handle_leaderboard()`

#### Phase 1 → Phase 2 Mapping (Module 4)

| Phase 1 Function | Phase 2 Class & Method | Behavior Preserved |
| :--- | :--- | :--- |
| `get_student` / `get_student_name` | `MentoringStore.find_student` / `get_student_name` | Centralized lookup + ID fallback |
| `get_action_timeline_category` | `ActionItem.get_timeline_category()` | Moved onto `ActionItem` (single source of truth) |
| `summarize_actions()` | `ProgressTracker.summarize_actions()` | Exact counts & percentage calculation |
| `daily_follow_up_radar()` | `ProgressMenu.handle_daily_radar()` → `ProgressTracker.get_daily_radar()` | `[!]` Overdue section + `[★]` Due Today section |
| `view_pending_timeline()` | `ProgressMenu.handle_pending_timeline()` → `ProgressTracker.get_pending_timeline()` | Exact days overdue / due today / due in N days |
| `view_completed()` | `ProgressMenu.handle_completed_archive()` → `ProgressTracker.get_completed_archive()` | Numbered archive list |
| `student_summary()` | `ProgressMenu.handle_student_scorecard()` → `ProgressTracker.get_student_scorecard()` | Scorecard + 4-tier rating + action breakdown |
| `students_needing_attention()` | `ProgressMenu.handle_at_risk_students()` → `ProgressTracker.get_students_needing_attention()` | Same flagging condition (`overdue > 0` or `< 50%` with `total > 1`) |
| `cohort_dashboard()` | `ProgressMenu.handle_cohort_dashboard()` → `ProgressTracker.get_cohort_dashboard()` | Total students, action breakdown, overall `%` |
| `student_leaderboard()` | `ProgressMenu.handle_leaderboard()` → `ProgressTracker.get_leaderboard()` | Sorted descending by completion `%` |
| `progress_menu()` | `ProgressMenu.run()` | Options 1–8 identical |

---

### F. Application Entry Point (`main.py`)

#### `MentoringApp` *(Composes Store, Managers, and Menus)*
- **Responsibility:** Bootstraps the system once and runs the top-level main menu loop.
- **Initialization (`__init__`) Flow:**
  1. Instantiate `self.store = MentoringStore()` and call `self.store.load_sample_data()`.
  2. Instantiate the 4 managers, each receiving `self.store`:
     - `StudentMentorManager(self.store)`
     - `MeetingManager(self.store)`
     - `ActionManager(self.store)`
     - `ProgressTracker(self.store)`
  3. Instantiate the 4 menus, each receiving its manager and `self.store`:
     - `StudentMentorMenu(...)`
     - `MeetingMenu(...)`
     - `ActionMenu(...)`
     - `ProgressMenu(...)`
- **Main Menu (`run()`):**
  - Displays the exact same 1–5 Main Menu options (updating banner subtitle from `Phase 1 Application` to `Phase 2: Object-Oriented`).
  - Option `1` → `self.student_menu.run()`
  - Option `2` → `self.meeting_menu.run()`
  - Option `3` → `self.action_menu.run()`
  - Option `4` → `self.progress_menu.run()`
  - Option `5` → Exit cleanly.

---

## 5. End-to-End Menu Workflow Verification

Because all 4 modules share **one `MentoringStore` instance** passed through composition, cross-module operations work seamlessly just like Phase 1—without global variables:

```mermaid
sequenceDiagram
    actor User
    participant App as MentoringApp
    participant Store as MentoringStore
    participant M1 as StudentMentorMenu / Manager
    participant M2 as MeetingMenu / Manager
    participant M3 as ActionMenu / Manager
    participant M4 as ProgressMenu / Tracker

    App->>Store: load_sample_data()
    User->>App: Select 1 (Student & Mentor)
    App->>M1: run() -> Add Student S107 & Assign M101
    M1->>Store: append Student(S107, mentor_id=M101)
    User->>App: Select 2 (Meeting Management)
    App->>M2: run() -> Schedule Meeting for S107
    M2->>Store: find_student(S107) -> suggests M101 -> append Meeting(MT106)
    User->>App: Select 3 (Action Management)
    App->>M3: run() -> Add Action for S107 (linked to MT106)
    M3->>Store: append ActionItem(A111, Pending)
    User->>App: Select 4 (Progress Tracking)
    App->>M4: run() -> Daily Radar / Scorecard(S107) / Cohort Dashboard
    M4->>Store: read students + actions (includes S107 & A111 live)
```

### Checklist to Verify Functional Parity After Refactoring
Run through these exact menu paths to demonstrate identical behavior to Phase 1:
1. **Menu 1 → Option 2 & 7:** Verify all 6 seeded students (`S101–S106`) and 4 mentors (`M101–M104`) render with correct mentor/mentee links (`S103` shows `Not Assigned`).
2. **Menu 1 → Option 1 & 8:** Add a new student (e.g., `S107`) without a mentor, then use Option 8 to assign a mentor.
3. **Menu 2 → Option 1 & 4:** Schedule a meeting for `S107` (verify assigned mentor is suggested as default `[M101]`), then update notes / mark it `Completed`.
4. **Menu 3 → Option 1 & 5:** Create an action item for `S107` (with invalid past date check), then mark an action item completed (and verify re-completing gives `"Already Completed"`).
5. **Menu 4 → Options 1, 4, 5, 6, 7:**
   - **Option 1 (Radar):** Shows `A103`, `A108` under Overdue and `A102`, `A110` under Due Today.
   - **Option 4 (Scorecard):** Enter `S101` → 4 tasks, 1 completed (25.0%), 1 overdue → `"Needs Attention (Has Overdue Tasks)"`.
   - **Option 5 (At-Risk):** Flags `S101` and `S105`.
   - **Option 6 (Cohort Dashboard):** Updates live as new students/actions are added or completed in Menus 1–3.
   - **Option 7 (Leaderboard):** Ranks `S104` (100%) at `#1`, `S101` (25%) below `S102`/`S105`/`S106` accordingly.

---

## 6. Recommended Team Implementation Order (No Merge Conflicts)

1. **Step 1 — Shared Core (`src/core/`):** Agree as a team on `Person`, `MentoringStore`, and `BaseMenu` signatures first (plus `ActionItem` and `Meeting` / `Student` / `Mentor` `from_dict` interfaces).
2. **Step 2 — Parallel Module Refactoring (1 Module per Member):**
   - **Member 1 (`students.py`):** Implement `Mentor(Person)`, `Student(Person)`, `StudentMentorManager`, `StudentMentorMenu`.
   - **Member 2 (`meetings.py`):** Implement `Meeting`, `MeetingManager`, `MeetingMenu`.
   - **Member 3 (`actions.py`):** Implement `ActionItem`, `ActionManager`, `ActionMenu`.
   - **Member 4 (`progress.py`):** Implement `ProgressTracker`, `ProgressMenu`.
3. **Step 3 — Integration (`main.py`):** Wire `MentoringStore` + all 4 Managers + all 4 Menus into `MentoringApp` and execute the 5-step menu parity checklist above.
