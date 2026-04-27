from datetime import datetime

import pytest

from pawpal_system import Owner, Pet, Task, Scheduler


def make_sample_pet():
    scheduler = Scheduler()
    owner = Owner(id="owner1", name="John Doe", email="john@example.com")
    pet = Pet(
        id="pet1",
        name="Buddy",
        species="Dog",
        breed="Golden Retriever",
        owner=owner,
        scheduler=scheduler,
    )
    owner.add_pet(pet)
    return scheduler, owner, pet


@pytest.fixture
def sample_med_task():
    _, _, pet = make_sample_pet()
    return Task(
        id="task_med",
        title="Give medicine",
        description="Administer daily pill",
        due_date=datetime.now(),
        pet=pet,
        duration_minutes=10,
        priority="high",
    )


@pytest.fixture
def sample_tasks():
    _, _, pet = make_sample_pet()
    now = datetime.now()
    return [
        Task(
            id="task1",
            title="Morning walk",
            description="Walk the dog",
            due_date=now,
            pet=pet,
            duration_minutes=30,
            priority="high",
        ),
        Task(
            id="task2",
            title="Feed dinner",
            description="Give food",
            due_date=now,
            pet=pet,
            duration_minutes=20,
            priority="medium",
        ),
        Task(
            id="task3",
            title="Brush coat",
            description="Grooming session",
            due_date=now,
            pet=pet,
            duration_minutes=15,
            priority="low",
        ),
    ]
