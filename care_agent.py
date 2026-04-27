from datetime import datetime
from typing import List, Dict, Any

from llm_client import OpenAIClient
from rag_retriever import PetCareRetriever


class CarePlanningAgent:
    def __init__(self, model: str = "gpt-3.5-turbo"):
        self.retriever = PetCareRetriever()
        self.llm = OpenAIClient(model=model)

    def classify_task(self, task) -> str:
        text = f"{task.title} {task.description}".lower()

        if "med" in text or "medicine" in text or "pill" in text:
            return "medicine"
        if "feed" in text or "food" in text or "meal" in text:
            return "feeding"
        if "walk" in text or "exercise" in text:
            return "walking"
        if "groom" in text or "brush" in text or "bath" in text:
            return "grooming"
        if "vet" in text or "check" in text or "appointment" in text:
            return "health"
        return "general"

    def retrieve_guidance(self, task) -> List[Dict[str, Any]]:
        query = f"{self.classify_task(task)} {task.title} {task.description}"
        return self.retriever.retrieve(query, top_k=3)

    def apply_focus_bonus(self, category: str, care_focus: str) -> int:
        focus_weights = {
            "Urgent health tasks": {"medicine": 5, "health": 4},
            "Routine care": {"feeding": 3, "walking": 3, "grooming": 2},
            "Play & bonding": {"walking": 4, "general": 2},
            "Nutrition & feeding": {"feeding": 5},
            "Grooming & wellness": {"grooming": 5, "health": 2},
            "Balanced": {},
        }
        return focus_weights.get(care_focus, {}).get(category, 0)

    def score_task(self, task, retrieved_docs: List[Dict[str, Any]], care_focus: str = "Balanced") -> int:
        score = 0
        category = self.classify_task(task)

        if task.priority == "high":
            score += 5
        elif task.priority == "medium":
            score += 3
        else:
            score += 1

        category_bonus = {
            "medicine": 5,
            "feeding": 4,
            "walking": 3,
            "grooming": 2,
            "health": 4,
            "general": 1,
        }
        score += category_bonus.get(category, 1)
        score += self.apply_focus_bonus(category, care_focus)
        score += len(retrieved_docs)
        score += sum(int(doc.get("score", 0)) for doc in retrieved_docs)

        if task.due_date and task.due_date.date() == datetime.now().date():
            score += 1

        return score

    def plan_tasks(self, tasks, available_minutes: int, care_focus: str = "Balanced"):
        unfinished_tasks = [task for task in tasks if not task.completed]
        retrieved_context: Dict[str, List[Dict[str, Any]]] = {}
        scored_tasks = []

        for task in unfinished_tasks:
            docs = self.retrieve_guidance(task)
            retrieved_context[task.id] = docs
            score = self.score_task(task, docs, care_focus)
            scored_tasks.append((score, task))

        scored_tasks.sort(key=lambda item: item[0], reverse=True)

        planned = []
        warnings = []
        total_minutes = 0

        for score, task in scored_tasks:
            if total_minutes + task.duration_minutes <= available_minutes:
                planned.append(task)
                total_minutes += task.duration_minutes
            else:
                warnings.append(
                    f"'{task.title}' was not scheduled because it would exceed the available time."
                )

        return planned, warnings, retrieved_context

    def check_plan(self, planned_tasks: List[Any]) -> List[str]:
        warnings = []
        seen_times: Dict[str, Any] = {}

        for task in planned_tasks:
            time_key = task.due_date.isoformat() if task.due_date else task.title
            if time_key in seen_times:
                warnings.append(
                    f"Conflict: '{seen_times[time_key].title}' and '{task.title}' are scheduled for the same time ({task.due_date.strftime('%Y-%m-%d %I:%M %p')})."
                )
            else:
                seen_times[time_key] = task

        return warnings

    def revise_plan(self, planned_tasks: List[Any], warnings: List[str], retrieved_context: Dict[str, Any]) -> str:
        if not self.llm.enabled:
            return "No LLM revision applied. OpenAI is not configured."

        prompt = (
            "You are a pet care assistant. Review the following planned tasks and retrieved guidance. "
            "Return a brief revision note explaining whether the plan is sound and any improvements. "
            "Do not change task IDs or details.\n\nPlanned tasks:\n"
        )

        for task in planned_tasks:
            prompt += f"- {task.title} ({task.duration_minutes} min, priority: {task.priority})\n"

        if warnings:
            prompt += "\nWarnings:\n"
            for warning in warnings:
                prompt += f"- {warning}\n"

        prompt += "\nRetrieved guidance summaries:\n"
        for task_id, docs in retrieved_context.items():
            prompt += f"Task {task_id}:\n"
            for doc in docs:
                prompt += f"  - {doc.get('title')}: {doc.get('content', '')[:100]}...\n"

        response = self.llm.generate_response(prompt, max_tokens=220)
        return response or "The planner reviewed the schedule without any external revision."

    def explain_plan(self, planned_tasks: List[Any], retrieved_context: Dict[str, Any], revision: str) -> List[str]:
        explanations = []

        for task in planned_tasks:
            docs = retrieved_context.get(task.id, [])
            category = self.classify_task(task)
            reason = f"{task.title} is scheduled as a {task.priority}-priority {category} task."
            if docs:
                reason += f" Based on guidance from '{docs[0]['title']}'."
            explanations.append(reason)

        if revision:
            explanations.append(f"Revision insight: {revision}")

        return explanations

    def calculate_confidence(self, planned_tasks: List[Any], warnings: List[str]) -> float:
        confidence = 0.9

        if not planned_tasks:
            return 0.2
        if warnings:
            confidence -= 0.2
        if len(planned_tasks) < 2:
            confidence -= 0.1
        if self.llm.enabled:
            confidence += 0.05

        return round(max(min(confidence, 0.95), 0.1), 2)

    def generate_plan(self, tasks, available_minutes: int, care_focus: str = "Balanced"):
        planned, warnings, retrieved_context = self.plan_tasks(tasks, available_minutes, care_focus)
        conflict_warnings = self.check_plan(planned)
        warnings.extend(conflict_warnings)

        revision_notes = self.revise_plan(planned, warnings, retrieved_context)
        explanations = self.explain_plan(planned, retrieved_context, revision_notes)
        confidence = self.calculate_confidence(planned, warnings)

        return {
            "planned_tasks": planned,
            "warnings": warnings,
            "explanations": explanations,
            "retrieved_context": retrieved_context,
            "confidence": confidence,
            "llm_available": self.llm.enabled,
            "revision_notes": revision_notes,
            "care_focus": care_focus,
        }
