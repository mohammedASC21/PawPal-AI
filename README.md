# PawPal AI: Reliable Pet-Care Planning Agent with RAG

## Project Overview

**PawPal AI** is an intelligent pet-care management system that combines a web interface, retrieval-augmented generation (RAG), and multi-phase agentic planning to help pet owners create organized, conflict-free daily care schedules. The system not only prioritizes tasks but explains its reasoning and provides confidence scores for generated plans.

### Original Project Foundation

This project extends **PawPal+** (developed in Modules 1-3), which was a foundational pet-care management app built with Streamlit. The original PawPal+ allowed users to add pets with detailed metadata, create and schedule care tasks, view daily schedules, and detect simple scheduling conflicts. It featured data persistence with JSON files and basic task filtering/sorting capabilities. While useful for task organization, PawPal+ lacked intelligent prioritization and guidance-aware planning.

### Why PawPal AI Matters

Busy pet owners often juggle competing care requirements—medications must happen at specific times, exercise varies by age/breed, and multiple pets create complex scheduling challenges. Rather than a simple to-do list, PawPal AI acts as an intelligent planning assistant that:
- Retrieves evidence-based pet-care guidance for each task
- Intelligently prioritizes tasks based on urgency, care focus, and available guidance
- Detects scheduling conflicts before they happen
- Optionally uses AI to refine and explain the plan
- Provides a confidence score so users know how reliable the recommendation is

## Videos

### App Demo
Watch a demonstration of PawPal AI in action: [App Demo Video](https://www.loom.com/share/e47182e5ed564d698106e9a4808f9b55)

### Code Demo
[Code walkthrough and explanation video - [Code Demo Video](https://www.loom.com/share/34738a500a80495bb9f4614e3abb6aca)

---

## Architecture Overview

PawPal AI uses a **layered system architecture** with clear separation between the user interface, planning intelligence, data management, and verification. 

```
User Input (pet data, available time, care focus)
    ↓
CarePlanningAgent (classifies + scores tasks)
    ↓
PetCareRetriever (pulls relevant guidance)
    ↓
OpenAIClient (optional LLM revision with fallback)
    ↓
Human Review (user verifies plan before execution)
```

**Key Components:**

1. **Streamlit UI**: Web interface for pet management, task creation, health tracking, and plan review
2. **CarePlanningAgent**: Orchestrates four-phase workflow (Plan → Check → Revise → Explain)
3. **PetCareRetriever**: RAG system that queries a local pet-care knowledge base
4. **OpenAIClient**: Optional LLM integration for intelligent plan revision (with graceful fallback)
5. **DataPersistence**: JSON-based storage for all pets, tasks, health records, and expenses
6. **Automated Tests**: 7 unit tests + integration tests validate reliability

![PawPal AI System Architecture](./assets/mermaid-diagram%20(1).png)

See [SYSTEM_DIAGRAM.md](./SYSTEM_DIAGRAM.md) for a detailed visual architecture.

---

## Setup Instructions

### Prerequisites
- Python 3.8+
- pip package manager
- (Optional) OpenAI API key for intelligent plan revision

### Installation

1. **Clone/navigate to the project directory:**
   ```bash
   cd ai110-module2show-pawpal-starter
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **(Optional) Configure OpenAI API:**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
   Without this, the system uses heuristic planning (fully functional fallback).

4. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```
   The app opens at `http://localhost:8501`

5. **(Optional) Run tests:**
   ```bash
   pytest tests/test_rag_agent.py -v
   ```

### Project Structure
```
ai110-module2show-pawpal-starter/
├── app.py                    # Main Streamlit UI
├── care_agent.py             # Agentic planning logic
├── rag_retriever.py          # RAG system
├── llm_client.py             # OpenAI wrapper
├── data_persistence.py       # JSON serialization
├── pawpal_system.py          # Data models
├── requirements.txt          # Dependencies
├── data/
│   ├── pet_care_kb.json      # Knowledge base
│   ├── owner.json            # Saved owner data
│   ├── pets.json             # Saved pet profiles
│   ├── tasks.json            # Saved tasks
│   └── expenses.json         # Saved expenses
└── tests/
    ├── conftest.py           # Test fixtures
    └── test_rag_agent.py     # AI planner tests
```

---

## Sample Interactions

### Example 1: Basic Care Plan with Balanced Focus

**Input:**
- **Owner**: Sarah with 2 pets (Buddy the dog, Whiskers the cat)
- **Available Time**: 120 minutes
- **Care Focus**: "Balanced"
- **Pending Tasks**:
  - Morning walk (30 min, high priority)
  - Give medication (5 min, high priority)
  - Feed dinner (20 min, high priority)
  - Playtime (20 min, low priority)
  - Brush coat (15 min, low priority)

**AI Output:**
```
📋 AI Care Plan Generated

Care Focus: Balanced | Available Time: 120 min | LLM Status: available

Recommended Plan:
- Morning walk for Buddy (30 min, high priority)
- Give medication for Buddy (5 min, high priority)
- Feed dinner for both pets (20 min, high priority)
- Playtime for Buddy (20 min, low priority)
- Brush coat for Buddy (15 min, low priority)

Why the AI chose this plan:
- Morning walk is scheduled as a high-priority walking task. Based on guidance from 'Exercise and Walking'.
- Give medication is scheduled as a high-priority medicine task. Based on guidance from 'Medication Safety'.
- Feed dinner is scheduled as a high-priority feeding task. Based on guidance from 'Feeding Reminder'.
- (etc.)

Warnings:
(None - no conflicts detected)

Retrieved Pet-Care Guidance:
- Medication Safety: Pet medication tasks should be treated as high priority...
- Exercise and Walking: Dogs need exercise for physical health...

Confidence Score: 0.85
```

---

### Example 2: Health-Focused Plan with Urgent Health Tasks

**Input:**
- **Owner**: John with 1 pet (Rocky the dog with active medications)
- **Available Time**: 90 minutes
- **Care Focus**: "Urgent health tasks"
- **Pending Tasks**:
  - Morning walk (30 min, medium priority)
  - Medication (5 min, high priority)
  - Playtime (20 min, low priority)
  - Vet checkup (60 min, high priority)

**AI Output:**
```
📋 AI Care Plan Generated

Care Focus: Urgent health tasks | Available Time: 90 min | LLM Status: available

Recommended Plan:
- Medication for Rocky (5 min, high priority)
- Vet checkup for Rocky (60 min, high priority)
- Morning walk for Rocky (30 min, medium priority)

Why the AI chose this plan:
- Medication is scheduled as a high-priority medicine task. **Focus boosted** because care focus is "Urgent health tasks".
- Vet checkup is scheduled as a high-priority health task. **Focus boosted** for health-focused planning.
- Playtime was not scheduled because it would exceed available time.

Warnings:
- 'Playtime' was not scheduled because it would exceed the available time.

Confidence Score: 0.78 (reduced due to unscheduled tasks)
```

---

### Example 3: Nutrition & Feeding Focus

**Input:**
- **Owner**: Maria with 3 pets (2 dogs, 1 cat with special diet needs)
- **Available Time**: 60 minutes
- **Care Focus**: "Nutrition & feeding"
- **Pending Tasks**:
  - Feed breakfast (15 min, high priority)
  - Feed lunch (15 min, medium priority)
  - Feed dinner (15 min, high priority)
  - Playgroup at park (30 min, low priority)
  - Morning walk (30 min, medium priority)

**AI Output:**
```
📋 AI Care Plan Generated

Care Focus: Nutrition & feeding | Available Time: 60 min | LLM Status: not configured

Recommended Plan:
- Feed breakfast for all pets (15 min, high priority)
- Feed lunch for all pets (15 min, medium priority)
- Feed dinner for all pets (15 min, high priority)

Why the AI chose this plan:
- Feed breakfast is scheduled as a high-priority feeding task. **Care focus bonus applied**.
- Feed lunch is scheduled as a medium-priority feeding task. **Care focus bonus applied**.
- Feed dinner is scheduled as a high-priority feeding task. **Care focus bonus applied**.
- Playgroup and Morning walk were not scheduled to prioritize nutrition tasks.

Warnings:
- 'Morning walk' was not scheduled because it would exceed the available time.
- 'Playgroup at park' was not scheduled because it would exceed the available time.

Retrieved Pet-Care Guidance:
- Feeding Reminder: Feeding tasks should be scheduled consistently. Fresh water should be available...

Confidence Score: 0.88
Revision Notes: No LLM revision applied. OpenAI is not configured. (System still generated a solid plan!)
```

---

## Design Decisions

### Why I Used a Local Knowledge Base for RAG

I used a local pet-care knowledge base because it makes the project easier to run, test, and reproduce. A local knowledge base also makes the system more transparent because I can show exactly what information the AI retrieved before generating the plan.

The trade-off is that the knowledge base is small. It cannot cover every pet-care situation, breed, illness, or emergency. However, for this project, a small and focused knowledge base is a good fit because the goal is to demonstrate how RAG can improve decision-making in a controlled way.

### Why I Used an Agentic Planning Workflow

I used an agentic workflow because pet-care planning is more than ranking tasks. A useful planner should look at priorities, available time, care focus, conflicts, and safety reminders before giving a recommendation.

The Plan → Check → Revise → Explain structure helped me organize the AI behavior clearly. It also made the system easier to test because each phase has a specific job.

### Why OpenAI Is Optional

I made OpenAI support optional because I wanted the app to work even when an API key is not available. This makes the project easier for someone else to run from GitHub. If OpenAI is configured, the system can add more intelligent revision notes. If it is not configured, the app still works using heuristic planning.

The trade-off is that fallback mode is less flexible than an LLM. However, it is more predictable and easier to test.

### Why I Added Data Persistence

The original version was mostly session-based. I added JSON persistence so users can save, load, and clear their data. This makes the app feel more realistic because pet profiles, health records, expenses, and tasks should not disappear every time the app restarts.

### Why I Added Health and Expense Tracking

I added health records and expense tracking because pet care is not only about daily tasks. Real pet owners also need to track medications, vaccinations, vet visits, weight history, and costs. These features make the project feel more like a complete pet-care assistant.

---

## Testing Summary

### Tests Implemented
- ✅ **Task classification**: Verifies medicine/feeding/walking/grooming/health categories are correctly identified
- ✅ **Priority handling**: Confirms high-priority tasks are ranked first
- ✅ **Confidence scoring**: Validates score stays within 0.1–0.95 range
- ✅ **Retrieved context**: Ensures RAG returns structured guidance for each task
- ✅ **Care focus behavior**: Verifies focus-based bonuses actually change task ordering
- ✅ **OpenAI fallback**: Tests system works when OpenAI is unavailable
- ✅ **Conflict warnings**: Confirms scheduling conflicts are detected

**Test Results**: 
```
tests/test_rag_agent.py::test_agent_retrieves_medication_guidance PASSED
tests/test_rag_agent.py::test_agent_prioritizes_high_priority_tasks PASSED
tests/test_rag_agent.py::test_agent_returns_confidence_score PASSED
tests/test_rag_agent.py::test_agent_returns_retrieved_context PASSED
tests/test_rag_agent.py::test_agent_respects_care_focus PASSED
tests/test_rag_agent.py::test_agent_supports_fallback_without_openai PASSED
tests/test_rag_agent.py::test_agent_checks_for_conflict_warnings PASSED

7 passed in 0.04s ✅
```

### What Worked
- **RAG scoring and ranking**: Tasks are consistently prioritized correctly
- **Focus weights**: The care focus feature genuinely changes task order as intended
- **Fallback behavior**: System gracefully degrades without OpenAI
- **Conflict detection**: Time-based conflicts are reliably caught
- **Data persistence**: All entities (pets, tasks, health records, expenses) load/save correctly

### What Was Challenging
- **Tuning focus weights**: Initial values were too aggressive (always picking focus tasks). Iterated to find balance.
- **LLM prompt engineering**: The revision prompt needed careful framing to ensure LLM doesn't change task IDs or contradict the plan.
- **Confidence score justification**: Determining what makes a "good" plan (0.85+) vs. "needs review" (0.6-0.75) required thinking about real user scenarios.

### What I Learned
1. **Testing AI systems is hard**: You can test individual components easily, but end-to-end behavior is nuanced. The care focus feature needed specific test cases to validate.
2. **Fallback-first design pays off**: Designing the heuristic planner first, then adding the LLM layer, made both more robust.
3. **Explainability is crucial**: Users care less about a perfect score than understanding *why* a task was chosen. The explanation feature is as important as the plan itself.
4. **RAG is safer than pure generation**: Having a curated knowledge base made the system reliable and trustworthy, even in a portfolio context.

---

## Reflection: What This Project Taught Me

### About AI
This project taught me that building an AI system is not just about calling an AI model. A useful AI system needs structure around it: data, retrieval, planning, testing, fallback behavior, and explanations. The most important part was learning how to connect the AI feature to the actual app logic so it changes how the system behaves.

I also learned that simple systems can still be powerful when they are designed carefully. The RAG retriever is not a huge database, but it makes the planner more grounded. The agentic workflow is not a fully autonomous robot, but it gives the system a clear reasoning process. The confidence score is not perfect, but it gives users a signal that the plan should be reviewed.

Working on this project also helped me understand the value of reliability testing. AI outputs can look confident even when they are missing context. Tests, warnings, and fallback behavior make the system more trustworthy.

One helpful AI suggestion during this project was adding a fallback mode for OpenAI. That made the app more reliable and easier to run. One flawed AI suggestion was trying to add too much complexity too quickly. I had to step back and make sure the system stayed understandable, testable, and connected to the original PawPal+ project.

Overall, PawPal AI helped me see AI engineering as a full system design problem. The model or agent is only one part. The surrounding architecture is what makes the system useful, responsible, and reliable.


If I were to expand this project in production, I'd add:
- Real-time notifications and reminders
- Integration with veterinary records (e.g., vaccine due dates)
- Multi-pet household conflict resolution
- User feedback loop (learning which plans users accept vs. adjust)
- Mobile app for on-the-go plan review

---

## How to Explore the Code

1. **Start with `app.py`**: See the full Streamlit UI and data persistence integration
2. **Read `care_agent.py`**: Understand the four-phase planning workflow
3. **Check `rag_retriever.py`**: See how guidance is retrieved and scored
4. **Review `tests/test_rag_agent.py`**: Understand what the system should do
5. **Look at `SYSTEM_DIAGRAM.md`**: Visualize how components connect



Questions? Feel free to explore the code and tests—they're designed to be readable and self-documenting.

---

**Run `streamlit run app.py` and add your first pet! 🐾**# PawPal-AI
