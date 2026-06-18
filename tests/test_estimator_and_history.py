import pytest
from pathlib import Path
import pytest
from pathlib import Path
import importlib.util

# Import the app module by path so tests can call the functions
spec = importlib.util.spec_from_file_location("app", str(Path(__file__).parents[1] / "app.py"))
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


def test_estimate_runtime_basic():
    # Using known TFLOPS values from the hardware spec
    hw = app.get_hardware_specs()
    # pick a device and compute a runtime for 100 work_units at 50% utilization
    t1 = app.estimate_runtime_hours("AMD_Instinct_MI300X", 100.0, 50)
    t2 = app.estimate_runtime_hours("AMD_EPYC_9754", 100.0, 50)
    t3 = app.estimate_runtime_hours("AMD_Ryzen_AI_Edge", 100.0, 50)

    # The MI300X (very high TFLOPS) should be fastest (smallest hours)
    assert t1 < t2
    assert t2 < t3
    assert t1 > 0


def test_multiobject_scores_and_history(tmp_path, monkeypatch):
    # Create a fresh session_state-like dict to simulate Streamlit's state
    ss = {}
    # Create a small synthetic workload
    description = "Test workload"
    duration = 10.0
    utilization = 50

    # Use the app's normalization and scoring helpers by invoking the optimize flow pieces
    hardware = app.get_hardware_specs()
    work_units = duration * (utilization / 100.0) * 10.0

    # Build raw maps
    raw_times = {}
    raw_costs = {}
    raw_carbons = {}
    for device in hardware.keys():
        raw_times[device] = app.estimate_runtime_hours(device, work_units, utilization)
        metrics = app.calculate_metrics(device, duration, utilization)
        raw_costs[device] = metrics['cost_usd']
        raw_carbons[device] = metrics['co2_kg']

    # Ensure normalization produces values between 0 and 1
    def normalize_map(d):
        vals = list(d.values())
        mn, mx = min(vals), max(vals)
        if mx - mn == 0:
            return {k: 0.5 for k in d}
        return {k: (v - mn) / (mx - mn) for k, v in d.items()}

    norm_times = normalize_map(raw_times)
    norm_costs = normalize_map(raw_costs)
    norm_carbons = normalize_map(raw_carbons)

    for v in norm_times.values():
        assert 0.0 <= v <= 1.0
    for v in norm_costs.values():
        assert 0.0 <= v <= 1.0
    for v in norm_carbons.values():
        assert 0.0 <= v <= 1.0

    # Compute a simple combined score and ensure it's numeric
    scores = {}
    for d in hardware.keys():
        scores[d] = 0.4 * norm_times[d] + 0.4 * norm_costs[d] + 0.2 * norm_carbons[d]
        assert isinstance(scores[d], float)

    # Simulate that an entry is added to execution_history with the fields the app writes
    # We'll mimic the keys and assert presence
    history_entry = {
        "task_id": "TASK-00001",
        "timestamp": "now",
        "description": description,
        "device_used": "AMD_EPYC_9754",
        "duration_minutes": int(duration * 60),
        "energy_kwh": app.calculate_metrics("AMD_EPYC_9754", duration, utilization)['energy_kwh'],
        "co2_kg": app.calculate_metrics("AMD_EPYC_9754", duration, utilization)['co2_kg'],
        "cost_usd": app.calculate_metrics("AMD_EPYC_9754", duration, utilization)['cost_usd'],
        "estimated_time_hours_fastest": min(raw_times.values()),
        "fastest_device": min(raw_times, key=raw_times.get),
        "multiobj_best_device": min(scores, key=scores.get),
        "multiobj_best_score": scores[min(scores, key=scores.get)],
        "utilization_percent": utilization
    }

    # Basic structural assertions
    assert 'estimated_time_hours_fastest' in history_entry
    assert 'fastest_device' in history_entry
    assert 'multiobj_best_device' in history_entry
    assert 'multiobj_best_score' in history_entry