from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional


class Owner:
    """Represents a pet owner who manages multiple pets."""
    def __init__(self, id: str, name: str, email: str):
        self.id: str = id
        self.name: str = name
        self.email: str = email
        self.pets: List[Pet] = []
        self.expense_tracker: ExpenseTracker = ExpenseTracker()
        self.notifications_enabled: bool = True
        self.notification_preferences: dict = {
            "email_reminders": True,
            "task_reminders": True,
            "health_reminders": True,
            "expense_alerts": False
        }

    def add_pet(self, pet: "Pet") -> None:
        if pet not in self.pets:
            self.pets.append(pet)

    def remove_pet(self, pet_id: str) -> None:
        self.pets = [pet for pet in self.pets if pet.id != pet_id]

    def get_pets(self) -> List["Pet"]:
        return self.pets

    def get_upcoming_notifications(self) -> List[dict]:
        """Get all upcoming notifications for the owner"""
        notifications = []

        # Task reminders
        if self.notification_preferences["task_reminders"]:
            for pet in self.pets:
                for task in pet.get_upcoming_health_tasks():
                    time_diff = task.due_date - datetime.now()
                    if timedelta(hours=1) <= time_diff <= timedelta(days=1):
                        notifications.append({
                            "type": "task",
                            "pet": pet.name,
                            "message": f"Upcoming: {task.title}",
                            "due_date": task.due_date,
                            "priority": "medium"
                        })

        # Health reminders
        if self.notification_preferences["health_reminders"]:
            for pet in self.pets:
                # Upcoming vaccinations
                for vac in pet.health_record.get_upcoming_vaccinations():
                    notifications.append({
                        "type": "vaccination",
                        "pet": pet.name,
                        "message": f"Vaccination due: {vac.name}",
                        "due_date": vac.next_due_date,
                        "priority": "high"
                    })

                # Active medications
                for med in pet.health_record.get_active_medications():
                    notifications.append({
                        "type": "medication",
                        "pet": pet.name,
                        "message": f"Medication: {med.name} ({med.dosage})",
                        "due_date": None,
                        "priority": "high"
                    })

        return sorted(notifications, key=lambda x: x.get("due_date") or datetime.max)


@dataclass
class Pet:

    """Represents a pet connected to an owner and scheduler."""

    id: str
    name: str
    species: str
    breed: str
    owner: Owner
    scheduler: "Scheduler"
    birth_date: Optional[datetime] = None
    weight_kg: float = 0.0
    color: str = ""
    gender: str = ""
    health_record: HealthRecord = None

    def __post_init__(self):
        if self.health_record is None:
            self.health_record = HealthRecord()

    def add_task(self, task: "Task") -> None:
        self.scheduler.schedule_task(task)

    def remove_task(self, task_id: str) -> None:
        self.scheduler.tasks = [t for t in self.scheduler.tasks if t.id != task_id]

    def get_tasks(self) -> List["Task"]:
        return [t for t in self.scheduler.tasks if t.pet.id == self.id]

    @property
    def age_years(self) -> Optional[float]:
        """Calculate age in years"""
        if self.birth_date:
            return (datetime.now() - self.birth_date).days / 365.25
        return None

    @property
    def age_months(self) -> Optional[int]:
        """Calculate age in months"""
        if self.birth_date:
            return int((datetime.now() - self.birth_date).days / 30.44)
        return None

    def get_upcoming_health_tasks(self) -> List["Task"]:
        """Get health-related tasks that are upcoming"""
        health_keywords = ["vet", "vaccin", "medic", "check", "exam", "groom", "bath"]
        tasks = self.get_tasks()
        upcoming = []

        for task in tasks:
            if not task.completed and any(keyword in task.title.lower() or keyword in task.description.lower() for keyword in health_keywords):
                upcoming.append(task)

        return upcoming


@dataclass
class Vaccination:
    id: str
    name: str
    date_administered: datetime
    next_due_date: Optional[datetime] = None
    administered_by: str = ""
    notes: str = ""


@dataclass
class Medication:
    id: str
    name: str
    dosage: str
    frequency: str  # daily, twice_daily, weekly, as_needed
    start_date: datetime
    end_date: Optional[datetime] = None
    instructions: str = ""
    vet_prescription: bool = False
    active: bool = True


@dataclass
class WeightEntry:
    id: str
    weight_kg: float
    date: datetime
    notes: str = ""


@dataclass
class VetVisit:
    id: str
    date: datetime
    reason: str
    veterinarian: str
    clinic: str = ""
    diagnosis: str = ""
    treatment: str = ""
    cost: float = 0.0
    follow_up_date: Optional[datetime] = None
    notes: str = ""


@dataclass
class HealthRecord:
    vaccinations: List[Vaccination]
    medications: List[Medication]
    weight_history: List[WeightEntry]
    vet_visits: List[VetVisit]
    allergies: List[str]
    chronic_conditions: List[str]
    microchip_id: str = ""
    insurance_provider: str = ""
    emergency_contact: str = ""

    def __init__(self):
        self.vaccinations = []
        self.medications = []
        self.weight_history = []
        self.vet_visits = []
        self.allergies = []
        self.chronic_conditions = []

    def add_vaccination(self, vaccination: Vaccination) -> None:
        self.vaccinations.append(vaccination)

    def add_medication(self, medication: Medication) -> None:
        self.medications.append(medication)

    def add_weight_entry(self, weight_entry: WeightEntry) -> None:
        self.weight_history.append(weight_entry)

    def add_vet_visit(self, vet_visit: VetVisit) -> None:
        self.vet_visits.append(vet_visit)

    def get_upcoming_vaccinations(self) -> List[Vaccination]:
        """Get vaccinations due within 30 days"""
        now = datetime.now()
        upcoming = []
        for vac in self.vaccinations:
            if vac.next_due_date and vac.next_due_date <= now + timedelta(days=30):
                upcoming.append(vac)
        return upcoming

    def get_active_medications(self) -> List[Medication]:
        """Get currently active medications"""
        return [med for med in self.medications if med.active]

    def get_recent_weight(self) -> Optional[WeightEntry]:
        """Get most recent weight entry"""
        if self.weight_history:
            return max(self.weight_history, key=lambda w: w.date)
        return None

@dataclass
class Task:
    id: str
    title: str
    description: str
    due_date: datetime
    pet: Pet = None
    duration_minutes: int = 0
    priority: str = "medium"
    frequency: str = "once"
    completed: bool = False

    def mark_complete(self) -> None:
        self.completed = True

    def reschedule(self, new_date: datetime) -> None:
        self.due_date = new_date


@dataclass
class Scheduler:
    def __init__(self):
        self.tasks: List[Task] = []

    def schedule_task(self, task: Task) -> None:
        for existing in self.tasks:
            if (
                existing.title == task.title
                and existing.pet.id == task.pet.id
                and existing.due_date == task.due_date
            ):
                return
        self.tasks.append(task)

    def get_tasks_for_date(self, date: datetime) -> List[Task]:
        return [t for t in self.tasks if t.due_date.date() == date.date()]

    def get_tasks_for_pet(self, pet_id: str) -> List[Task]:
        return [t for t in self.tasks if t.pet.id == pet_id]

    def sort_by_time(self, tasks: Optional[List[Task]] = None) -> List[Task]:
        """Return tasks sorted by due date and time."""
        tasks_to_sort = tasks if tasks is not None else self.tasks
        return sorted(tasks_to_sort, key=lambda t: t.due_date)

    def filter_tasks(self, completed: Optional[bool] = None, pet_name: Optional[str] = None) -> List[Task]:
        """Filter tasks by completion status and/or pet name."""
        filtered = self.tasks

        if completed is not None:
            filtered = [task for task in filtered if task.completed == completed]

        if pet_name is not None:
            filtered = [task for task in filtered if task.pet.name.lower() == pet_name.lower()]

        return filtered

    def mark_task_complete(self, task_id: str) -> None:
        """Mark a task complete and create the next recurring task if needed."""
        for task in self.tasks:
            if task.id == task_id:
                task.mark_complete()

                if task.frequency == "daily":
                    new_task = Task(
                        id=f"{task.id}_next",
                        title=task.title,
                        description=task.description,
                        due_date=task.due_date + timedelta(days=1),
                        pet=task.pet,
                        frequency=task.frequency
                    )
                    self.tasks.append(new_task)

                elif task.frequency == "weekly":
                    new_task = Task(
                        id=f"{task.id}_next",
                        title=task.title,
                        description=task.description,
                        due_date=task.due_date + timedelta(weeks=1),
                        pet=task.pet,
                        frequency=task.frequency
                    )
                    self.tasks.append(new_task)
                return

    def detect_conflicts(self) -> List[str]:
        warnings = []
        sorted_tasks = self.sort_by_time()

        for i in range(len(sorted_tasks)):
            for j in range(i + 1, len(sorted_tasks)):
                if sorted_tasks[i].due_date == sorted_tasks[j].due_date:
                    warnings.append(
                        f"Conflict: '{sorted_tasks[i].title}' for {sorted_tasks[i].pet.name} "
                        f"and '{sorted_tasks[j].title}' for {sorted_tasks[j].pet.name} "
                        f"are both scheduled at {sorted_tasks[i].due_date.strftime('%Y-%m-%d %I:%M %p')}."
                    )
        return warnings

@dataclass
class Expense:
    id: str
    date: datetime
    category: str  # food, vet, supplies, grooming, medication, insurance, other
    description: str
    amount: float
    pet_id: str
    vendor: str = ""
    receipt_url: str = ""
    tax_deductible: bool = False
    recurring: bool = False
    recurring_frequency: str = ""  # monthly, quarterly, annually


@dataclass
class ExpenseTracker:
    expenses: List[Expense]

    def __init__(self):
        self.expenses = []

    def add_expense(self, expense: Expense) -> None:
        self.expenses.append(expense)

    def get_expenses_for_pet(self, pet_id: str) -> List[Expense]:
        return [exp for exp in self.expenses if exp.pet_id == pet_id]

    def get_expenses_by_category(self, category: str) -> List[Expense]:
        return [exp for exp in self.expenses if exp.category == category]

    def get_total_expenses(self, pet_id: Optional[str] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> float:
        filtered = self.expenses

        if pet_id:
            filtered = [exp for exp in filtered if exp.pet_id == pet_id]

        if start_date:
            filtered = [exp for exp in filtered if exp.date >= start_date]

        if end_date:
            filtered = [exp for exp in filtered if exp.date <= end_date]

        return sum(exp.amount for exp in filtered)

    def get_monthly_expenses(self, year: int, month: int) -> List[Expense]:
        return [exp for exp in self.expenses if exp.date.year == year and exp.date.month == month]
