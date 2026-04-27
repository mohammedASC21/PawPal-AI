import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from pawpal_system import Owner, Pet, Task, Scheduler, Vaccination, Medication, WeightEntry, VetVisit, HealthRecord, Expense


class DataPersistence:
    """Handles saving and loading of PawPal data to/from JSON files"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        self.owner_file = self.data_dir / "owner.json"
        self.pets_file = self.data_dir / "pets.json"
        self.tasks_file = self.data_dir / "tasks.json"
        self.expenses_file = self.data_dir / "expenses.json"

    def save_owner(self, owner: Owner) -> None:
        """Save owner data to JSON file"""
        owner_data = {
            "id": owner.id,
            "name": owner.name,
            "email": owner.email,
            "notifications_enabled": owner.notifications_enabled,
            "notification_preferences": owner.notification_preferences
        }

        with open(self.owner_file, 'w', encoding='utf-8') as f:
            json.dump(owner_data, f, indent=2, default=str)

    def load_owner(self) -> Optional[Owner]:
        """Load owner data from JSON file"""
        if not self.owner_file.exists():
            return None

        try:
            with open(self.owner_file, 'r', encoding='utf-8') as f:
                owner_data = json.load(f)

            owner = Owner(
                id=owner_data["id"],
                name=owner_data["name"],
                email=owner_data["email"]
            )
            owner.notifications_enabled = owner_data.get("notifications_enabled", True)
            owner.notification_preferences = owner_data.get("notification_preferences", {
                "email_reminders": True,
                "task_reminders": True,
                "health_reminders": True,
                "expense_alerts": False
            })

            return owner
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading owner data: {e}")
            return None

    def save_pets(self, pets: List[Pet]) -> None:
        """Save all pets data to JSON file"""
        pets_data = []
        for pet in pets:
            pet_data = {
                "id": pet.id,
                "name": pet.name,
                "species": pet.species,
                "breed": pet.breed,
                "birth_date": pet.birth_date.isoformat() if pet.birth_date else None,
                "weight_kg": pet.weight_kg,
                "color": pet.color,
                "gender": pet.gender,
                "health_record": self._serialize_health_record(pet.health_record)
            }
            pets_data.append(pet_data)

        with open(self.pets_file, 'w', encoding='utf-8') as f:
            json.dump(pets_data, f, indent=2, default=str)

    def load_pets(self, owner: Owner, scheduler: Scheduler) -> List[Pet]:
        """Load pets data from JSON file"""
        if not self.pets_file.exists():
            return []

        try:
            with open(self.pets_file, 'r', encoding='utf-8') as f:
                pets_data = json.load(f)

            pets = []
            for pet_data in pets_data:
                # Parse birth_date
                birth_date = None
                if pet_data.get("birth_date"):
                    try:
                        birth_date = datetime.fromisoformat(pet_data["birth_date"])
                    except ValueError:
                        birth_date = None

                # Create pet
                pet = Pet(
                    id=pet_data["id"],
                    name=pet_data["name"],
                    species=pet_data["species"],
                    breed=pet_data["breed"],
                    owner=owner,
                    scheduler=scheduler,
                    birth_date=birth_date,
                    weight_kg=pet_data.get("weight_kg", 0.0),
                    color=pet_data.get("color", ""),
                    gender=pet_data.get("gender", "")
                )

                # Load health record
                if "health_record" in pet_data:
                    pet.health_record = self._deserialize_health_record(pet_data["health_record"])

                pets.append(pet)

            return pets
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading pets data: {e}")
            return []

    def save_tasks(self, tasks: List[Task]) -> None:
        """Save all tasks data to JSON file"""
        tasks_data = []
        for task in tasks:
            task_data = {
                "id": task.id,
                "title": task.title,
                "description": task.description,
                "due_date": task.due_date.isoformat(),
                "pet_id": task.pet.id,
                "duration_minutes": task.duration_minutes,
                "priority": task.priority,
                "frequency": task.frequency,
                "completed": task.completed
            }
            tasks_data.append(task_data)

        with open(self.tasks_file, 'w', encoding='utf-8') as f:
            json.dump(tasks_data, f, indent=2, default=str)

    def load_tasks(self, pets: List[Pet], scheduler: Scheduler) -> List[Task]:
        """Load tasks data from JSON file and associate with pets"""
        if not self.tasks_file.exists():
            return []

        try:
            with open(self.tasks_file, 'r', encoding='utf-8') as f:
                tasks_data = json.load(f)

            tasks = []
            # Create a pet lookup dictionary
            pet_lookup = {pet.id: pet for pet in pets}

            for task_data in tasks_data:
                pet_id = task_data["pet_id"]
                if pet_id in pet_lookup:
                    task = Task(
                        id=task_data["id"],
                        title=task_data["title"],
                        description=task_data["description"],
                        due_date=datetime.fromisoformat(task_data["due_date"]),
                        pet=pet_lookup[pet_id],
                        duration_minutes=task_data["duration_minutes"],
                        priority=task_data["priority"],
                        frequency=task_data["frequency"],
                        completed=task_data["completed"]
                    )
                    tasks.append(task)
                    scheduler.tasks.append(task)

            return tasks
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Error loading tasks data: {e}")
            return []

    def save_expenses(self, expenses: List[Expense]) -> None:
        """Save all expenses data to JSON file"""
        expenses_data = []
        for expense in expenses:
            expense_data = {
                "id": expense.id,
                "date": expense.date.isoformat(),
                "category": expense.category,
                "description": expense.description,
                "amount": expense.amount,
                "pet_id": expense.pet_id,
                "vendor": expense.vendor,
                "tax_deductible": expense.tax_deductible,
                "recurring": expense.recurring,
                "recurring_frequency": expense.recurring_frequency
            }
            expenses_data.append(expense_data)

        with open(self.expenses_file, 'w', encoding='utf-8') as f:
            json.dump(expenses_data, f, indent=2, default=str)

    def load_expenses(self, owner: Owner) -> List[Expense]:
        """Load expenses data from JSON file"""
        if not self.expenses_file.exists():
            return []

        try:
            with open(self.expenses_file, 'r', encoding='utf-8') as f:
                expenses_data = json.load(f)

            expenses = []
            for expense_data in expenses_data:
                expense = Expense(
                    id=expense_data["id"],
                    date=datetime.fromisoformat(expense_data["date"]),
                    category=expense_data["category"],
                    description=expense_data["description"],
                    amount=expense_data["amount"],
                    pet_id=expense_data["pet_id"],
                    vendor=expense_data["vendor"],
                    tax_deductible=expense_data.get("tax_deductible", False),
                    recurring=expense_data.get("recurring", False),
                    recurring_frequency=expense_data.get("recurring_frequency", "")
                )
                expenses.append(expense)
                owner.expense_tracker.expenses.append(expense)

            return expenses
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"Error loading expenses data: {e}")
            return []

    def save_all_data(self, owner: Owner, scheduler: Scheduler) -> None:
        """Save all data (owner, pets, tasks, expenses)"""
        try:
            self.save_owner(owner)
            self.save_pets(owner.get_pets())
            self.save_tasks(scheduler.tasks)
            self.save_expenses(owner.expense_tracker.expenses)
            print("✅ All data saved successfully!")
        except Exception as e:
            print(f"❌ Error saving data: {e}")

    def load_all_data(self, scheduler: Scheduler) -> Optional[Owner]:
        """Load all data and return owner object"""
        try:
            # Load owner first
            owner = self.load_owner()
            if not owner:
                return None

            # Clear existing data to prevent duplicates
            scheduler.tasks = []
            owner.pets = []
            owner.expense_tracker.expenses = []

            # Load pets
            pets = self.load_pets(owner, scheduler)
            for pet in pets:
                owner.add_pet(pet)

            # Load tasks
            self.load_tasks(pets, scheduler)

            # Load expenses
            self.load_expenses(owner)

            print("✅ All data loaded successfully!")
            return owner

        except Exception as e:
            print(f"❌ Error loading data: {e}")
            return None

    def _serialize_health_record(self, health_record: HealthRecord) -> Dict[str, Any]:
        """Convert HealthRecord to serializable dictionary"""
        return {
            "vaccinations": [
                {
                    "id": v.id,
                    "name": v.name,
                    "date_administered": v.date_administered.isoformat(),
                    "next_due_date": v.next_due_date.isoformat() if v.next_due_date else None,
                    "administered_by": v.administered_by,
                    "notes": v.notes
                } for v in health_record.vaccinations
            ],
            "medications": [
                {
                    "id": m.id,
                    "name": m.name,
                    "dosage": m.dosage,
                    "frequency": m.frequency,
                    "start_date": m.start_date.isoformat(),
                    "end_date": m.end_date.isoformat() if m.end_date else None,
                    "instructions": m.instructions,
                    "vet_prescription": m.vet_prescription,
                    "active": m.active
                } for m in health_record.medications
            ],
            "weight_history": [
                {
                    "id": w.id,
                    "weight_kg": w.weight_kg,
                    "date": w.date.isoformat(),
                    "notes": w.notes
                } for w in health_record.weight_history
            ],
            "vet_visits": [
                {
                    "id": v.id,
                    "date": v.date.isoformat(),
                    "reason": v.reason,
                    "veterinarian": v.veterinarian,
                    "clinic": v.clinic,
                    "diagnosis": v.diagnosis,
                    "treatment": v.treatment,
                    "cost": v.cost,
                    "follow_up_date": v.follow_up_date.isoformat() if v.follow_up_date else None,
                    "notes": v.notes
                } for v in health_record.vet_visits
            ],
            "allergies": health_record.allergies,
            "chronic_conditions": health_record.chronic_conditions,
            "microchip_id": health_record.microchip_id,
            "insurance_provider": health_record.insurance_provider,
            "emergency_contact": health_record.emergency_contact
        }

    def _deserialize_health_record(self, data: Dict[str, Any]) -> HealthRecord:
        """Convert dictionary back to HealthRecord"""
        health_record = HealthRecord()

        # Load vaccinations
        for v_data in data.get("vaccinations", []):
            vaccination = Vaccination(
                id=v_data["id"],
                name=v_data["name"],
                date_administered=datetime.fromisoformat(v_data["date_administered"]),
                next_due_date=datetime.fromisoformat(v_data["next_due_date"]) if v_data.get("next_due_date") else None,
                administered_by=v_data.get("administered_by", ""),
                notes=v_data.get("notes", "")
            )
            health_record.add_vaccination(vaccination)

        # Load medications
        for m_data in data.get("medications", []):
            medication = Medication(
                id=m_data["id"],
                name=m_data["name"],
                dosage=m_data["dosage"],
                frequency=m_data["frequency"],
                start_date=datetime.fromisoformat(m_data["start_date"]),
                end_date=datetime.fromisoformat(m_data["end_date"]) if m_data.get("end_date") else None,
                instructions=m_data.get("instructions", ""),
                vet_prescription=m_data.get("vet_prescription", False),
                active=m_data.get("active", True)
            )
            health_record.add_medication(medication)

        # Load weight history
        for w_data in data.get("weight_history", []):
            weight_entry = WeightEntry(
                id=w_data["id"],
                weight_kg=w_data["weight_kg"],
                date=datetime.fromisoformat(w_data["date"]),
                notes=w_data.get("notes", "")
            )
            health_record.add_weight_entry(weight_entry)

        # Load vet visits
        for v_data in data.get("vet_visits", []):
            vet_visit = VetVisit(
                id=v_data["id"],
                date=datetime.fromisoformat(v_data["date"]),
                reason=v_data["reason"],
                veterinarian=v_data["veterinarian"],
                clinic=v_data.get("clinic", ""),
                diagnosis=v_data.get("diagnosis", ""),
                treatment=v_data.get("treatment", ""),
                cost=v_data.get("cost", 0.0),
                follow_up_date=datetime.fromisoformat(v_data["follow_up_date"]) if v_data.get("follow_up_date") else None,
                notes=v_data.get("notes", "")
            )
            health_record.add_vet_visit(vet_visit)

        # Load other data
        health_record.allergies = data.get("allergies", [])
        health_record.chronic_conditions = data.get("chronic_conditions", [])
        health_record.microchip_id = data.get("microchip_id", "")
        health_record.insurance_provider = data.get("insurance_provider", "")
        health_record.emergency_contact = data.get("emergency_contact", "")

        return health_record