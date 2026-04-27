from care_agent import CarePlanningAgent


def test_agent_retrieves_medication_guidance(sample_med_task):
    agent = CarePlanningAgent()
    category = agent.classify_task(sample_med_task)
    assert category == "medicine"


def test_agent_prioritizes_high_priority_tasks(sample_tasks):
    agent = CarePlanningAgent()
    result = agent.generate_plan(sample_tasks, available_minutes=60)
    assert result["planned_tasks"]
    assert result["planned_tasks"][0].priority == "high"


def test_agent_returns_confidence_score(sample_tasks):
    agent = CarePlanningAgent()
    result = agent.generate_plan(sample_tasks, available_minutes=60)
    assert 0 <= result["confidence"] <= 1


def test_agent_returns_retrieved_context(sample_tasks):
    agent = CarePlanningAgent()
    result = agent.generate_plan(sample_tasks, available_minutes=60)
    assert "retrieved_context" in result
    assert isinstance(result["retrieved_context"], dict)


def test_agent_respects_care_focus(sample_tasks, sample_med_task):
    agent = CarePlanningAgent()
    health_result = agent.generate_plan(
        sample_tasks + [sample_med_task],
        available_minutes=60,
        care_focus="Urgent health tasks",
    )
    feeding_result = agent.generate_plan(sample_tasks, available_minutes=60, care_focus="Nutrition & feeding")

    assert any(agent.classify_task(task) in ["medicine", "health"] for task in health_result["planned_tasks"])
    assert any(agent.classify_task(task) == "feeding" for task in feeding_result["planned_tasks"])


def test_agent_supports_fallback_without_openai(sample_tasks, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    agent = CarePlanningAgent()
    assert agent.llm.enabled is False
    result = agent.generate_plan(sample_tasks, available_minutes=60)
    assert "revision_notes" in result
    assert isinstance(result["revision_notes"], str)


def test_agent_checks_for_conflict_warnings(sample_tasks):
    agent = CarePlanningAgent()
    duplicated_tasks = sample_tasks + [sample_tasks[0]]
    result = agent.generate_plan(duplicated_tasks, available_minutes=180)
    assert "warnings" in result
    assert isinstance(result["warnings"], list)
