import streamlit as st
from datetime import datetime, date, time
from uuid import uuid4

from pawpal_system import Owner, Pet, Task, Scheduler, Vaccination, Medication, WeightEntry, VetVisit, Expense
from data_persistence import DataPersistence


st.set_page_config(page_title="PawPal AI", page_icon="🐾", layout="centered")
st.title("🐾 PawPal AI")


def init_state():
    if "scheduler" not in st.session_state:
        st.session_state.scheduler = Scheduler()

    if "data_persistence" not in st.session_state:
        st.session_state.data_persistence = DataPersistence()

    # Try to load existing data
    if "owner" not in st.session_state:
        owner = st.session_state.data_persistence.load_all_data(st.session_state.scheduler)
        if owner:
            st.session_state.owner = owner
        else:
            # Create new owner if no saved data exists
            st.session_state.owner = Owner(
                id="owner1",
                name="Jordan",
                email="jordan@example.com"
            )


def save_data():
    """Save all current data to persistent storage"""
    try:
        st.session_state.data_persistence.save_all_data(
            st.session_state.owner,
            st.session_state.scheduler
        )
    except Exception as e:
        st.error(f"Error saving data: {e}")


init_state()

owner = st.session_state.owner
scheduler = st.session_state.scheduler
data_persistence = st.session_state.data_persistence

# Data management section
st.subheader("💾 Data Management")

col1, col2, col3 = st.columns(3)
with col1:
    if st.button("💾 Save All Data", help="Save all current data to persistent storage"):
        save_data()
        st.success("Data saved successfully!")

with col2:
    if st.button("🔄 Load Data", help="Reload data from storage"):
        owner = data_persistence.load_all_data(scheduler)
        if owner:
            st.session_state.owner = owner
            st.success("Data loaded successfully!")
            st.rerun()
        else:
            st.warning("No saved data found.")

with col3:
    if st.button("🗑️ Clear All Data", help="Clear all data (irreversible!)"):
        if st.checkbox("Confirm: Delete all data permanently"):
            # Clear all data
            st.session_state.owner = Owner(
                id="owner1",
                name="Jordan",
                email="jordan@example.com"
            )
            st.session_state.scheduler = Scheduler()
            # Delete data files
            import os
            for file in ["data/owner.json", "data/pets.json", "data/tasks.json", "data/expenses.json"]:
                try:
                    os.remove(file)
                except FileNotFoundError:
                    pass
            st.success("All data cleared!")
            st.rerun()

st.divider()

# Pet selection section (if pets exist)
if owner.get_pets():
    st.subheader("🐕 Select Active Pet")

    pet_names = [f"{pet.name} ({pet.species})" for pet in owner.get_pets()]
    selected_pet_display = st.selectbox(
        "Choose a pet to view details:",
        ["Overview of All Pets"] + pet_names,
        key="selected_pet"
    )

    if selected_pet_display != "Overview of All Pets":
        # Find the selected pet
        selected_pet_name = selected_pet_display.split(" (")[0]
        current_pet = next((pet for pet in owner.get_pets() if pet.name == selected_pet_name), None)

        if current_pet:
            st.markdown(f"## 🐾 {current_pet.name}'s Dashboard")

            # Quick stats
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Species", current_pet.species)
            with col2:
                st.metric("Age", f"{current_pet.age_years:.1f} years" if current_pet.age_years else "Unknown")
            with col3:
                st.metric("Tasks", len(current_pet.get_tasks()))
            with col4:
                active_meds = len(current_pet.health_record.get_active_medications())
                st.metric("Active Meds", active_meds)

            # Quick actions
            st.markdown("### Quick Actions")
            action_col1, action_col2, action_col3, action_col4 = st.columns(4)

            with action_col1:
                if st.button("📋 View Tasks", key=f"view_tasks_{current_pet.id}"):
                    st.session_state.view_section = "tasks"
                    st.rerun()

            with action_col2:
                if st.button("🏥 Health Records", key=f"view_health_{current_pet.id}"):
                    st.session_state.view_section = "health"
                    st.rerun()

            with action_col3:
                if st.button("💰 Expenses", key=f"view_expenses_{current_pet.id}"):
                    st.session_state.view_section = "expenses"
                    st.rerun()

            with action_col4:
                if st.button("📅 Today's Schedule", key=f"view_schedule_{current_pet.id}"):
                    st.session_state.view_section = "schedule"
                    st.rerun()

    st.divider()

st.markdown("Plan pet care tasks and generate today's schedule.")

st.markdown("Plan pet care tasks and generate today’s schedule.")

st.divider()

# -----------------------------
# Owner section
# -----------------------------
st.subheader("Owner Info")

owner_name = st.text_input("Owner name", value=owner.name)
owner_email = st.text_input("Owner email", value=owner.email)

# keep owner object updated
owner.name = owner_name
owner.email = owner_email

st.divider()

# -----------------------------
# Add pet section
# -----------------------------
st.subheader("Add a Pet")

# Common breeds by species
DOG_BREEDS = [
    "Mixed Breed",
    "Labrador Retriever",
    "German Shepherd",
    "Golden Retriever",
    "Bulldog",
    "Poodle",
    "Beagle",
    "Rottweiler",
    "German Shorthaired Pointer",
    "Yorkshire Terrier",
    "Boxer",
    "Dachshund",
    "Siberian Husky",
    "Great Dane",
    "Chihuahua",
    "Border Collie",
    "Pug",
    "Boston Terrier",
    "Shih Tzu",
    "Doberman Pinscher",
    "Australian Shepherd",
    "Miniature Schnauzer",
    "Cavalier King Charles Spaniel",
    "French Bulldog",
    "Bernese Mountain Dog",
    "Collie",
    "Havanese",
    "Cane Corso",
    "Mastiff",
    "Basset Hound"
]

CAT_BREEDS = [
    "Mixed Breed",
    "Domestic Shorthair",
    "Domestic Longhair",
    "Siamese",
    "Persian",
    "Maine Coon",
    "Ragdoll",
    "British Shorthair",
    "Abyssinian",
    "Birman",
    "Oriental Shorthair",
    "Sphynx",
    "Devon Rex",
    "Russian Blue",
    "American Shorthair",
    "Scottish Fold",
    "Bengal",
    "Norwegian Forest Cat",
    "Manx",
    "Egyptian Mau",
    "Burmese",
    "Tonkinese",
    "Ocicat",
    "Singapura",
    "Somali",
    "Balinese",
    "Cornish Rex",
    "Japanese Bobtail",
    "Himalayan",
    "Chartreux"
]

col1, col2 = st.columns(2)
with col1:
    pet_name = st.text_input("Pet name")
    species = st.selectbox("Species", ["Dog", "Cat", "Other"])
    
    # Dynamic breed selection based on species
    if species == "Dog":
        breed_options = DOG_BREEDS
    elif species == "Cat":
        breed_options = CAT_BREEDS
    else:
        breed_options = ["Mixed Breed", "Unknown"]
    
    breed = st.selectbox("Breed", breed_options)
    birth_date = st.date_input("Birth date (optional)", key="pet_birth", value=None)

with col2:
    weight = st.number_input("Weight (kg)", min_value=0.0, max_value=200.0, step=0.1, value=0.0, key="pet_weight")
    color = st.text_input("Color/Markings", key="pet_color")
    gender = st.selectbox("Gender", ["", "Male", "Female", "Unknown"], key="pet_gender")

if st.button("Add Pet"):
    if not pet_name.strip():
        st.warning("Please enter a pet name.")
    else:
        # Check for duplicate pet names
        existing_names = [pet.name.lower() for pet in owner.get_pets()]
        if pet_name.strip().lower() in existing_names:
            st.error(f"A pet named '{pet_name.strip()}' already exists!")
        else:
            new_pet = Pet(
                id=str(uuid4()),
                name=pet_name.strip(),
                species=species,
                breed=breed.strip() if breed.strip() else "Unknown",
                owner=owner,
                scheduler=scheduler,
                birth_date=datetime.combine(birth_date, time(0, 0)) if birth_date else None,
                weight_kg=weight if weight > 0 else 0.0,
                color=color.strip(),
                gender=gender if gender else ""
            )
            owner.add_pet(new_pet)
            save_data()  # Auto-save when pet is added
            st.success(f"{new_pet.name} was added and data saved!")
            st.rerun()  # Refresh to show new pet in dropdown

# show pets
if owner.get_pets():
    st.markdown("### Current Pets")
    for pet in owner.get_pets():
        with st.expander(f"🐾 {pet.name} ({pet.species})"):
            col1, col2, col3 = st.columns(3)

            with col1:
                st.write(f"**Breed:** {pet.breed}")
                st.write(f"**Age:** {f'{pet.age_years:.1f} years' if pet.age_years else 'Unknown'}")
                st.write(f"**Weight:** {f'{pet.weight_kg} kg' if pet.weight_kg else 'Not recorded'}")

            with col2:
                st.write(f"**Color:** {pet.color or 'Not specified'}")
                st.write(f"**Gender:** {pet.gender or 'Not specified'}")
                if pet.birth_date:
                    st.write(f"**Birth Date:** {pet.birth_date.strftime('%Y-%m-%d')}")

            with col3:
                active_meds = len(pet.health_record.get_active_medications())
                st.write(f"**Active Medications:** {active_meds}")
                upcoming_vacs = len(pet.health_record.get_upcoming_vaccinations())
                st.write(f"**Upcoming Vaccinations:** {upcoming_vacs}")
                task_count = len(pet.get_tasks())
                st.write(f"**Total Tasks:** {task_count}")
else:
    st.info("No pets added yet.")

st.divider()

# -----------------------------
# Add task section
# -----------------------------
st.subheader("Add a Task")

pets = owner.get_pets()

if not pets:
    st.warning("Add a pet first before creating tasks.")
else:
    pet_options = {f"{pet.name} ({pet.species})": pet for pet in pets}
    selected_pet_label = st.selectbox("Choose pet", list(pet_options.keys()))
    selected_pet = pet_options[selected_pet_label]

    # Common tasks by pet type
    common_tasks = {
        "Dog": [
            "Morning walk",
            "Evening walk",
            "Feed breakfast",
            "Feed dinner",
            "Playtime",
            "Brush coat",
            "Clean ears",
            "Trim nails",
            "Administer medication",
            "Training session",
            "Bath time",
            "Check teeth",
            "Vet appointment",
            "Socialization time"
        ],
        "Cat": [
            "Feed breakfast",
            "Feed dinner",
            "Clean litter box",
            "Brush fur",
            "Trim nails",
            "Playtime",
            "Administer medication",
            "Vet appointment",
            "Check teeth",
            "Litter box refill",
            "Water bowl refill",
            "Scratching post time"
        ],
        "Generic": [
            "Grooming session",
            "Health check",
            "Weight monitoring",
            "Behavior observation",
            "Emergency contact",
            "Supplies check",
            "Photo update",
            "Birthday celebration"
        ]
    }

    # Get tasks for selected pet's species plus generic tasks
    species_tasks = common_tasks.get(selected_pet.species, [])
    available_tasks = species_tasks + common_tasks["Generic"] + ["Custom Task"]

    task_selection = st.selectbox(
        "Choose a common task or select 'Custom Task'",
        available_tasks,
        index=0 if available_tasks else None
    )

    if task_selection == "Custom Task":
        task_title = st.text_input("Enter custom task title", value="")
        task_description = st.text_area("Task description", value="")
    else:
        task_title = task_selection
        # Provide default descriptions based on task type
        default_descriptions = {
            "Morning walk": "Take pet outside for exercise and bathroom break",
            "Evening walk": "Take pet outside for exercise and bathroom break",
            "Feed breakfast": "Provide morning meal",
            "Feed dinner": "Provide evening meal",
            "Playtime": "Interactive play session with pet",
            "Brush coat": "Groom pet's fur and check for issues",
            "Clean ears": "Check and clean pet's ears",
            "Trim nails": "Trim pet's nails to appropriate length",
            "Administer medication": "Give prescribed medication",
            "Training session": "Practice commands and behaviors",
            "Bath time": "Give pet a bath",
            "Check teeth": "Examine and clean pet's teeth",
            "Vet appointment": "Take pet to veterinarian",
            "Socialization time": "Allow pet to interact with others",
            "Clean litter box": "Empty and clean litter box",
            "Brush fur": "Groom cat's fur",
            "Litter box refill": "Add fresh litter to box",
            "Water bowl refill": "Ensure fresh water is available",
            "Scratching post time": "Provide scratching post access",
            "Grooming session": "General grooming and care",
            "Health check": "Monitor pet's overall health",
            "Weight monitoring": "Check pet's weight",
            "Behavior observation": "Note any behavioral changes",
            "Emergency contact": "Contact vet or emergency services if needed",
            "Supplies check": "Check and replenish pet supplies",
            "Photo update": "Take updated photos of pet",
            "Birthday celebration": "Celebrate pet's birthday"
        }
        task_description = st.text_area("Task description", value=default_descriptions.get(task_selection, ""))

    task_date = st.date_input("Task date", value=date.today())
    # Custom 12-hour time picker
    col1, col2, col3 = st.columns(3)
    with col1:
        hour = st.selectbox("Hour", list(range(1, 13)), index=7)  # Default to 8 AM
    with col2:
        minute = st.selectbox("Minute", ["00", "15", "30", "45"], index=0)
    with col3:
        am_pm = st.selectbox("AM/PM", ["AM", "PM"], index=0)

    # Convert to 24-hour time for datetime
    hour_24 = hour if am_pm == "AM" else (hour + 12 if hour != 12 else 12)
    if am_pm == "AM" and hour == 12:
        hour_24 = 0
    task_time = time(hour_24, int(minute))
    duration = st.number_input("Duration (minutes)", min_value=1, max_value=240, value=20)
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)

    if st.button("Add Task"):
        if not task_title.strip():
            st.warning("Please enter a task title.")
        else:
            due_date = datetime.combine(task_date, task_time)

            new_task = Task(
                id=str(uuid4()),
                title=task_title.strip(),
                description=task_description.strip(),
                due_date=due_date,
                pet=selected_pet,
                duration_minutes=int(duration),
                priority=priority
            )

            selected_pet.add_task(new_task)
            save_data()  # Auto-save when task is added
            st.success(f"Task '{new_task.title}' added for {selected_pet.name} and data saved!")

# show all tasks
if scheduler.tasks:
    st.markdown("### Current Tasks")
    for task in sorted(scheduler.tasks, key=lambda t: t.due_date):
        col1, col2, col3, col4, col5, col6, col7 = st.columns([2, 3, 2, 1, 1, 1, 1])

        with col1:
            st.write(f"**{task.due_date.strftime('%Y-%m-%d %I:%M %p')}**")
        with col2:
            st.write(f"**{task.title}**")
        with col3:
            st.write(task.pet.name)
        with col4:
            st.write(f"{task.duration_minutes}min")
        with col5:
            st.write(task.priority)
        with col6:
            status = "✅ Completed" if task.completed else "⏳ Pending"
            st.write(status)
        with col7:
            if st.button("🗑️", key=f"delete_{task.id}", help=f"Delete task: {task.title}"):
                scheduler.tasks = [t for t in scheduler.tasks if t.id != task.id]
                st.success(f"Task '{task.title}' deleted.")
                st.rerun()
else:
    st.info("No tasks added yet.")

st.divider()

# -----------------------------
# Generate today's schedule
# -----------------------------
st.subheader("Today's Schedule")

if st.button("Generate Schedule"):
    todays_tasks = scheduler.get_tasks_for_date(datetime.now())
    todays_tasks = sorted(todays_tasks, key=lambda t: t.due_date)

    if not todays_tasks:
        st.warning("No tasks scheduled for today.")
    else:
        schedule_rows = []
        for task in todays_tasks:
            schedule_rows.append({
                "Time": task.due_date.strftime("%I:%M %p"),
                "Task": task.title,
                "Pet": task.pet.name,
                "Duration": task.duration_minutes,
                "Priority": task.priority,
                "Status": "Completed" if task.completed else "Pending"
            })

        st.success("Schedule generated successfully.")
        st.table(schedule_rows)

conflicts = scheduler.detect_conflicts()

if conflicts:
    for warning in conflicts:
        st.warning(warning)

st.divider()

# -----------------------------
# Pet Health Management
# -----------------------------
st.subheader("🏥 Pet Health Management")

if owner.get_pets():
    health_tabs = st.tabs(["📋 Health Overview", "💉 Vaccinations", "💊 Medications", "⚖️ Weight Tracking", "🏥 Vet Visits"])

    with health_tabs[0]:
        st.markdown("### Health Overview")
        for pet in owner.get_pets():
            with st.expander(f"📊 {pet.name}'s Health Summary"):
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Age", f"{pet.age_years:.1f} years" if pet.age_years else "Unknown")
                    st.metric("Weight", f"{pet.weight_kg} kg" if pet.weight_kg else "Not recorded")

                with col2:
                    active_meds = len(pet.health_record.get_active_medications())
                    st.metric("Active Medications", active_meds)
                    upcoming_vacs = len(pet.health_record.get_upcoming_vaccinations())
                    st.metric("Upcoming Vaccinations", upcoming_vacs)

                with col3:
                    recent_weight = pet.health_record.get_recent_weight()
                    if recent_weight:
                        st.metric("Last Weight Check", f"{recent_weight.weight_kg} kg")
                        days_since = (datetime.now() - recent_weight.date).days
                        st.caption(f"{days_since} days ago")
                    else:
                        st.metric("Last Weight Check", "Never")

    with health_tabs[1]:
        st.markdown("### Vaccination Records")
        pet_for_vac = st.selectbox("Select pet for vaccination management", [pet.name for pet in owner.get_pets()], key="vac_pet")

        selected_pet_obj = next(pet for pet in owner.get_pets() if pet.name == pet_for_vac)

        # Add new vaccination
        with st.expander("➕ Add Vaccination"):
            vac_name = st.text_input("Vaccination name", key="vac_name")
            vac_date = st.date_input("Date administered", key="vac_date")
            next_due = st.date_input("Next due date (optional)", key="next_due", value=None)
            administered_by = st.text_input("Administered by", key="admin_by")
            vac_notes = st.text_area("Notes", key="vac_notes")

            if st.button("Add Vaccination", key="add_vac"):
                if vac_name.strip():
                    vaccination = Vaccination(
                        id=str(uuid4()),
                        name=vac_name.strip(),
                        date_administered=datetime.combine(vac_date, time(0, 0)),
                        next_due_date=datetime.combine(next_due, time(0, 0)) if next_due else None,
                        administered_by=administered_by.strip(),
                        notes=vac_notes.strip()
                    )
                    selected_pet_obj.health_record.add_vaccination(vaccination)
                    save_data()  # Auto-save health records
                    st.success("Vaccination record added and saved!")
                else:
                    st.warning("Please enter vaccination name.")

        # Display vaccinations
        if selected_pet_obj.health_record.vaccinations:
            st.markdown("#### Vaccination History")
            for vac in sorted(selected_pet_obj.health_record.vaccinations, key=lambda x: x.date_administered, reverse=True):
                with st.expander(f"💉 {vac.name} - {vac.date_administered.strftime('%Y-%m-%d')}"):
                    st.write(f"**Administered by:** {vac.administered_by or 'Not specified'}")
                    if vac.next_due_date:
                        st.write(f"**Next due:** {vac.next_due_date.strftime('%Y-%m-%d')}")
                    if vac.notes:
                        st.write(f"**Notes:** {vac.notes}")
        else:
            st.info("No vaccination records yet.")

    with health_tabs[2]:
        st.markdown("### Medication Management")
        pet_for_med = st.selectbox("Select pet for medication management", [pet.name for pet in owner.get_pets()], key="med_pet")

        selected_pet_obj = next(pet for pet in owner.get_pets() if pet.name == pet_for_med)

        # Add new medication
        with st.expander("➕ Add Medication"):
            med_name = st.text_input("Medication name", key="med_name")
            dosage = st.text_input("Dosage (e.g., '10mg twice daily')", key="med_dosage")
            frequency = st.selectbox("Frequency", ["daily", "twice_daily", "weekly", "as_needed"], key="med_freq")
            start_date = st.date_input("Start date", key="med_start")
            end_date = st.date_input("End date (optional)", key="med_end", value=None)
            instructions = st.text_area("Instructions", key="med_instructions")
            is_prescription = st.checkbox("Prescription medication", key="med_prescription")

            if st.button("Add Medication", key="add_med"):
                if med_name.strip() and dosage.strip():
                    medication = Medication(
                        id=str(uuid4()),
                        name=med_name.strip(),
                        dosage=dosage.strip(),
                        frequency=frequency,
                        start_date=datetime.combine(start_date, time(0, 0)),
                        end_date=datetime.combine(end_date, time(0, 0)) if end_date else None,
                        instructions=instructions.strip(),
                        vet_prescription=is_prescription
                    )
                    selected_pet_obj.health_record.add_medication(medication)
                    save_data()  # Auto-save health records
                    st.success("Medication added and saved!")
                else:
                    st.warning("Please enter medication name and dosage.")

        # Display medications
        if selected_pet_obj.health_record.medications:
            st.markdown("#### Current Medications")
            active_meds = selected_pet_obj.health_record.get_active_medications()
            if active_meds:
                for med in active_meds:
                    with st.expander(f"💊 {med.name} ({med.dosage})"):
                        st.write(f"**Frequency:** {med.frequency.replace('_', ' ')}")
                        st.write(f"**Start date:** {med.start_date.strftime('%Y-%m-%d')}")
                        if med.end_date:
                            st.write(f"**End date:** {med.end_date.strftime('%Y-%m-%d')}")
                        if med.instructions:
                            st.write(f"**Instructions:** {med.instructions}")
                        st.write(f"**Prescription:** {'Yes' if med.vet_prescription else 'No'}")
            else:
                st.info("No active medications.")
        else:
            st.info("No medication records yet.")

    with health_tabs[3]:
        st.markdown("### Weight Tracking")
        pet_for_weight = st.selectbox("Select pet for weight tracking", [pet.name for pet in owner.get_pets()], key="weight_pet")

        selected_pet_obj = next(pet for pet in owner.get_pets() if pet.name == pet_for_weight)

        # Add weight entry
        with st.expander("➕ Add Weight Entry"):
            weight = st.number_input("Weight (kg)", min_value=0.0, max_value=200.0, step=0.1, key="weight_value")
            weight_date = st.date_input("Date", key="weight_date")
            weight_notes = st.text_area("Notes (optional)", key="weight_notes")

            if st.button("Add Weight Entry", key="add_weight"):
                weight_entry = WeightEntry(
                    id=str(uuid4()),
                    weight_kg=weight,
                    date=datetime.combine(weight_date, time(0, 0)),
                    notes=weight_notes.strip()
                )
                selected_pet_obj.health_record.add_weight_entry(weight_entry)
                save_data()  # Auto-save health records
                st.success("Weight entry added and saved!")

        # Display weight history
        if selected_pet_obj.health_record.weight_history:
            st.markdown("#### Weight History")
            weights = sorted(selected_pet_obj.health_record.weight_history, key=lambda x: x.date, reverse=True)

            # Simple chart
            weight_data = {w.date.strftime('%Y-%m-%d'): w.weight_kg for w in weights}
            st.line_chart(weight_data)

            # Weight table
            for weight_entry in weights[:10]:  # Show last 10 entries
                with st.expander(f"⚖️ {weight_entry.weight_kg} kg - {weight_entry.date.strftime('%Y-%m-%d')}"):
                    if weight_entry.notes:
                        st.write(f"**Notes:** {weight_entry.notes}")
        else:
            st.info("No weight entries yet.")

    with health_tabs[4]:
        st.markdown("### Veterinary Visits")
        pet_for_vet = st.selectbox("Select pet for vet visit records", [pet.name for pet in owner.get_pets()], key="vet_pet")

        selected_pet_obj = next(pet for pet in owner.get_pets() if pet.name == pet_for_vet)

        # Add vet visit
        with st.expander("➕ Add Vet Visit"):
            visit_date = st.date_input("Visit date", key="visit_date")
            reason = st.text_input("Reason for visit", key="visit_reason")
            veterinarian = st.text_input("Veterinarian name", key="vet_name")
            clinic = st.text_input("Clinic name", key="clinic_name")
            diagnosis = st.text_area("Diagnosis", key="diagnosis")
            treatment = st.text_area("Treatment", key="treatment")
            cost = st.number_input("Cost ($)", min_value=0.0, step=0.01, key="visit_cost")
            follow_up = st.date_input("Follow-up date (optional)", key="follow_up", value=None)
            visit_notes = st.text_area("Additional notes", key="visit_notes")

            if st.button("Add Vet Visit", key="add_visit"):
                if reason.strip() and veterinarian.strip():
                    vet_visit = VetVisit(
                        id=str(uuid4()),
                        date=datetime.combine(visit_date, time(0, 0)),
                        reason=reason.strip(),
                        veterinarian=veterinarian.strip(),
                        clinic=clinic.strip(),
                        diagnosis=diagnosis.strip(),
                        treatment=treatment.strip(),
                        cost=cost,
                        follow_up_date=datetime.combine(follow_up, time(0, 0)) if follow_up else None,
                        notes=visit_notes.strip()
                    )
                    selected_pet_obj.health_record.add_vet_visit(vet_visit)
                    save_data()  # Auto-save health records
                    st.success("Vet visit record added and saved!")
                else:
                    st.warning("Please enter reason and veterinarian name.")

        # Display vet visits
        if selected_pet_obj.health_record.vet_visits:
            st.markdown("#### Visit History")
            for visit in sorted(selected_pet_obj.health_record.vet_visits, key=lambda x: x.date, reverse=True):
                with st.expander(f"🏥 {visit.reason} - {visit.date.strftime('%Y-%m-%d')}"):
                    st.write(f"**Veterinarian:** {visit.veterinarian}")
                    if visit.clinic:
                        st.write(f"**Clinic:** {visit.clinic}")
                    if visit.diagnosis:
                        st.write(f"**Diagnosis:** {visit.diagnosis}")
                    if visit.treatment:
                        st.write(f"**Treatment:** {visit.treatment}")
                    st.write(f"**Cost:** ${visit.cost:.2f}")
                    if visit.follow_up_date:
                        st.write(f"**Follow-up:** {visit.follow_up_date.strftime('%Y-%m-%d')}")
                    if visit.notes:
                        st.write(f"**Notes:** {visit.notes}")
        else:
            st.info("No vet visit records yet.")
else:
    st.info("Add pets first to manage their health records.")

st.divider()

# -----------------------------
# Expense Tracking
# -----------------------------
st.subheader("💰 Expense Tracking")

expense_tabs = st.tabs(["📊 Overview", "➕ Add Expense", "📈 Reports"])

with expense_tabs[0]:
    st.markdown("### Expense Overview")

    # Summary metrics
    total_expenses = owner.expense_tracker.get_total_expenses()
    monthly_expenses = owner.expense_tracker.get_total_expenses(
        start_date=datetime.now().replace(day=1)
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Expenses", f"${total_expenses:.2f}")
    with col2:
        st.metric("This Month", f"${monthly_expenses:.2f}")
    with col3:
        avg_monthly = total_expenses / max(1, (datetime.now().year * 12 + datetime.now().month) - (2024 * 12 + 1))  # Rough estimate
        st.metric("Avg Monthly", f"${avg_monthly:.2f}")

    # Expenses by pet
    if owner.get_pets():
        st.markdown("#### Expenses by Pet")
        pet_expenses = {}
        for pet in owner.get_pets():
            pet_expenses[pet.name] = owner.expense_tracker.get_total_expenses(pet_id=pet.id)

        st.bar_chart(pet_expenses)

with expense_tabs[1]:
    st.markdown("### Add New Expense")

    if owner.get_pets():
        expense_pet = st.selectbox("Pet", [pet.name for pet in owner.get_pets()], key="expense_pet")
        selected_pet_obj = next(pet for pet in owner.get_pets() if pet.name == expense_pet)

        expense_date = st.date_input("Date", key="expense_date")
        category = st.selectbox("Category", ["food", "vet", "supplies", "grooming", "medication", "insurance", "other"], key="expense_category")
        description = st.text_input("Description", key="expense_desc")
        amount = st.number_input("Amount ($)", min_value=0.01, step=0.01, key="expense_amount")
        vendor = st.text_input("Vendor (optional)", key="expense_vendor")
        tax_deductible = st.checkbox("Tax deductible", key="tax_deductible")
        recurring = st.checkbox("Recurring expense", key="recurring")

        if recurring:
            recurring_freq = st.selectbox("Frequency", ["monthly", "quarterly", "annually"], key="recurring_freq")
        else:
            recurring_freq = ""

        if st.button("Add Expense", key="add_expense"):
            if description.strip() and amount > 0:
                expense = Expense(
                    id=str(uuid4()),
                    date=datetime.combine(expense_date, time(0, 0)),
                    category=category,
                    description=description.strip(),
                    amount=amount,
                    pet_id=selected_pet_obj.id,
                    vendor=vendor.strip(),
                    tax_deductible=tax_deductible,
                    recurring=recurring,
                    recurring_frequency=recurring_freq
                )
                owner.expense_tracker.add_expense(expense)
                save_data()  # Auto-save expenses
                st.success("Expense added and saved successfully!")
            else:
                st.warning("Please enter description and amount.")
    else:
        st.info("Add pets first to track expenses.")

with expense_tabs[2]:
    st.markdown("### Expense Reports")

    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        report_pet = st.selectbox("Filter by pet", ["All pets"] + [pet.name for pet in owner.get_pets()], key="report_pet")
    with col2:
        report_category = st.selectbox("Filter by category", ["All categories", "food", "vet", "supplies", "grooming", "medication", "insurance", "other"], key="report_category")

    # Get filtered expenses
    filtered_expenses = owner.expense_tracker.expenses
    if report_pet != "All pets":
        pet_obj = next(pet for pet in owner.get_pets() if pet.name == report_pet)
        filtered_expenses = [exp for exp in filtered_expenses if exp.pet_id == pet_obj.id]
    if report_category != "All categories":
        filtered_expenses = [exp for exp in filtered_expenses if exp.category == report_category]

    if filtered_expenses:
        # Summary
        total_filtered = sum(exp.amount for exp in filtered_expenses)
        st.metric("Total for filters", f"${total_filtered:.2f}")

        # Recent expenses table
        st.markdown("#### Recent Expenses")
        recent_expenses = sorted(filtered_expenses, key=lambda x: x.date, reverse=True)[:10]

        expense_data = []
        for exp in recent_expenses:
            pet_name = next((pet.name for pet in owner.get_pets() if pet.id == exp.pet_id), "Unknown")
            expense_data.append({
                "Date": exp.date.strftime("%Y-%m-%d"),
                "Pet": pet_name,
                "Category": exp.category.title(),
                "Description": exp.description,
                "Amount": f"${exp.amount:.2f}",
                "Vendor": exp.vendor or "N/A"
            })

        st.table(expense_data)
    else:
        st.info("No expenses match the selected filters.")

st.divider()

# -----------------------------
# Notifications Dashboard
# -----------------------------
st.subheader("🔔 Notifications Dashboard")

notifications = owner.get_upcoming_notifications()

if notifications:
    st.markdown("### Upcoming Notifications")

    # Group by priority
    high_priority = [n for n in notifications if n["priority"] == "high"]
    medium_priority = [n for n in notifications if n["priority"] == "medium"]

    if high_priority:
        st.markdown("#### 🚨 High Priority")
        for notification in high_priority:
            with st.expander(f"🔴 {notification['pet']}: {notification['message']}"):
                if notification["due_date"]:
                    st.write(f"**Due:** {notification['due_date'].strftime('%Y-%m-%d %I:%M %p')}")
                st.write(f"**Type:** {notification['type'].title()}")

    if medium_priority:
        st.markdown("#### 🟡 Medium Priority")
        for notification in medium_priority:
            with st.expander(f"🟡 {notification['pet']}: {notification['message']}"):
                if notification["due_date"]:
                    st.write(f"**Due:** {notification['due_date'].strftime('%Y-%m-%d %I:%M %p')}")
                st.write(f"**Type:** {notification['type'].title()}")

    st.success(f"You have {len(notifications)} upcoming notifications.")
else:
    st.info("✅ No upcoming notifications. All caught up!")

st.divider()

from care_agent import CarePlanningAgent

st.divider()
st.subheader("PawPal AI Care Planner")

available_minutes = st.number_input(
    "How many minutes do you have for pet care today?",
    min_value=10,
    max_value=480,
    value=120
)

care_focus = st.selectbox(
    "What should PawPal prioritize today?",
    [
        "Balanced",
        "Urgent health tasks",
        "Routine care",
        "Play & bonding",
        "Nutrition & feeding",
        "Grooming & wellness",
    ],
    index=0,
)

if st.button("Generate AI Care Plan"):
    agent = CarePlanningAgent()
    result = agent.generate_plan(
        tasks=scheduler.tasks,
        available_minutes=available_minutes,
        care_focus=care_focus,
    )

    st.success("AI care plan generated.")
    status_text = "available" if result.get("llm_available") else "not configured"

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Care Focus", care_focus)
    with col2:
        st.metric("Available Minutes", f"{available_minutes} min")
    with col3:
        st.metric("LLM Status", status_text)

    st.markdown("### Recommended Plan")
    for task in result["planned_tasks"]:
        st.write(
            f"- **{task.title}** for **{task.pet.name}** "
            f"({task.duration_minutes} min, priority: {task.priority})"
        )

    st.markdown("### Why the AI chose this plan")
    for explanation in result["explanations"]:
        st.info(explanation)

    if result["warnings"]:
        st.markdown("### Warnings")
        for warning in result["warnings"]:
            st.warning(warning)

    st.markdown("### Retrieved Pet-Care Guidance")
    for task_id, docs in result["retrieved_context"].items():
        st.markdown(f"**Task:** {task_id}")
        for doc in docs:
            st.caption(f"{doc['title']} — Source: {doc.get('source', 'unknown')} (score: {doc.get('score', 0)})")
            st.write(doc.get("content", ""))

    st.markdown("### Revision Notes")
    st.info(result.get("revision_notes", "No revision notes available."))

    st.metric("Confidence Score", result["confidence"])

    st.caption(
        "Guardrail: PawPal AI is a scheduling assistant, not a veterinarian. "
        "For medication, illness, diet, or emergencies, contact a veterinarian."
    )