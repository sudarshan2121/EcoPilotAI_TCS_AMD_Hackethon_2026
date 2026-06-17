import pytest
from src.core.resource_manager import ResourceManager
from src.core.strategist import Strategist


def make_specs():
    return {
        "devA": {"power_idle": 10, "power_load": 100, "cost_per_hour": 1, "tflops": 10, "memory": 64},
        "devB": {"power_idle": 5, "power_load": 50, "cost_per_hour": 0.5, "tflops": 5, "memory": 32},
    }


def test_reservation_and_overlap():
    specs = make_specs()
    rm = ResourceManager(specs)

    # Reserve devA at hour 2 for 3 hours
    rid = rm.reserve("task1", "devA", 2, 3)
    assert rid is not None

    # Overlapping reservation should fail
    rid2 = rm.reserve("task2", "devA", 3, 2)
    assert rid2 is None

    # Non-overlapping on different device should succeed
    rid3 = rm.reserve("task3", "devB", 3, 2)
    assert rid3 is not None

    # Release the first reservation and try again
    ok = rm.release(rid)
    assert ok is True
    rid4 = rm.reserve("task4", "devA", 3, 2)
    assert rid4 is not None


def test_strategist_creates_plan():
    specs = make_specs()
    rm = ResourceManager(specs)
    strat = Strategist(engine=None, resource_manager=rm)

    workloads = [
        {"task_id": "T1", "description": "Train small model", "duration_hours": 2, "utilization": 50, "recommended_device": "devA"},
        {"task_id": "T2", "description": "Edge inference", "duration_hours": 1, "utilization": 20, "recommended_device": "devB"},
    ]

    plan = strat.plan(workloads, start_window=(0, 3))
    assert isinstance(plan, list)
    assert len(plan) == 2

    # Check that at least one reservation succeeded
    reserved = [p for p in plan if p.get('status') == 'reserved']
    assert len(reserved) >= 1


def test_llm_agent_fallback():
    specs = make_specs()
    rm = ResourceManager(specs)
    # unset GROQ_API_KEY to force fallback
    import os
    os.environ.pop('GROQ_API_KEY', None)
    from src.core.llm_agent import LLMAgent

    agent = LLMAgent(engine=None, resource_manager=rm)
    workloads = [{"task_id": "L1", "description": "Edge job", "duration_hours": 1, "utilization": 20, "recommended_device": "devB"}]
    plan = agent.propose_plan(workloads)
    assert isinstance(plan, list)
    assert len(plan) == 1
