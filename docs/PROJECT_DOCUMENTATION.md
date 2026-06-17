# GreenCompute AI Orchestrator — Project Documentation

## Project Title
GreenCompute AI Orchestrator — AMD x TCS Hackathon 2026 Prototype

## Problem Statement
Modern AI workloads (training, fine-tuning, and large-scale inference) consume large amounts of energy and generate significant carbon emissions. Organizations running these workloads must balance throughput, cost, and environmental impact while using heterogeneous hardware (high-performance GPUs, server CPUs, and edge devices). There is a need for an intelligent orchestration system that optimizes hardware placement and scheduling of AI workloads to minimize energy consumption and carbon emissions while preserving performance and cost-effectiveness.

## Aim
Design and implement a modular, demonstrable orchestration system that:
- Analyzes AI workloads and recommends optimal hardware (AMD accelerators, CPUs, and edge devices).
- Schedules workloads to minimize energy use and carbon emissions.
- Provides a user-friendly Streamlit dashboard for monitoring, simulation, and reporting.
- Demonstrates agentic behavior: deterministic strategist plus optional LLM-backed planner (Groq) for natural-language planning and scheduling.

## Objectives
- Build a demonstrable end-to-end prototype with UI, simulation, and analytics.
- Implement energy/carbon/cost calculators for different AMD hardware profiles.
- Implement a deterministic Workload Strategist and a Resource Manager for scheduling and reservations.
- Integrate an LLM-backed planner (opt-in) to accept natural-language plans and validate them deterministically.
- Provide unit tests, documentation, and demo scenarios for hackathon presentation.

## Solution Overview
GreenCompute AI Orchestrator provides a Streamlit dashboard (`app.py`) and a modular backend under `src/`:
- `src/utils/` — energy & cost calculators, workload classifiers, and data generation helpers.
- `src/core/engine.py` — orchestration engine for analyze→recommend→simulate flows.
- `src/core/resource_manager.py` — reservation manager that tracks per-device bookings and availability.
- `src/core/strategist.py` — deterministic planner that scores and reserves device/time slots heuristically.
- `src/core/llm_agent.py` — optional Groq-backed LLM planner; validates and reserves proposed allocations or falls back to the strategist.
- `app.py` — Streamlit UI: Dashboard, Workload Optimizer, Analytics, Comparator, Predictions, Reports.

Key features:
- Workload classification (LIGHT, MEDIUM, HEAVY) and device recommendation (AMD MI300X, EPYC, Ryzen AI Edge).
- Time-of-day carbon-aware scheduling: recommend start times to reduce carbon intensity.
- Resource reservation & strategist that can apply plans and track `reservation_id`.
- Demo mode with curated scenarios, guided tour, and exportable reports.
- Unit tests for core resource manager & strategist behavior.

## Detailed Features & Modules

### UI — `app.py`
- Multi-page Streamlit app with pages:
  - Dashboard: Trend charts, workload distribution, device performance.
  - Workload Optimizer: Describe workload, get hardware recommendation, calculate energy/carbon/cost, and run strategist/agent to schedule.
  - Analytics: Execution history, filter/search, per-task details and downloads (CSV/JSON), charts.
  - Comparator: Side-by-side device comparison for energy/cost/carbon.
  - Predictions: 30-day energy forecast and AI insights.
  - Reports: Export executive/detailed reports.
- Demo Mode: injects curated workloads into execution history for presentation.

### Resource Manager — `src/core/resource_manager.py`
- Purpose: Track reservations and availability for devices.
- API:
  - `check_availability(device, start_hour, duration_hours)` returns boolean.
  - `reserve(task_id, device, start_hour, duration_hours)` returns reservation id or None.
  - `release(reservation_id)` cancels reservation.
  - `snapshot()` returns counts of reservations per device.
- Implementation detail: hour-level slots, modular 24-hour timeline, single-concurrency per device (demo model).

### Strategist — `src/core/strategist.py`
- Purpose: Deterministic planner that picks device & start time using heuristics.
- Heuristics: prefer recommended device, penalize later starts, random tie-break.
- Uses ResourceManager to check availability and create reservations.

### LLM Agent — `src/core/llm_agent.py`
- Optional component that uses Groq (if `GROQ_API_KEY` set and SDK installed) to propose a JSON plan from natural language.
- Workflow:
  1. Build a structured prompt with workloads.
  2. Call Groq model and extract JSON array of allocations.
  3. Validate each allocation against ResourceManager and reserve slots.
  4. If any step fails, fallback to deterministic Strategist.
- Safety: does not log API keys; deterministic validation ensures only safe reservations are applied.

### Utilities — `src/utils/`
- Energy/carbon/cost calculators based on device specs.
- Workload classifier by keywords.
- Metrics aggregator for analytics.

### Tests — `tests/`
- Unit tests verify reservation overlap, reserve/release, strategist planning, and LLMAgent fallback.

## How this helps AMD and TCS

### Benefits for AMD
- Showcases AMD hardware (MI300X, EPYC, Ryzen AI Edge) strengths: TFLOPS-per-Watt, memory, and cost profiles.
- Demonstrates energy & carbon savings achievable by intelligent scheduling and device selection.
- Provides a demo-ready showcase (Streamlit & analytics) that speaks to AMD’s value proposition in sustainable AI workloads.

### Benefits for TCS
- TCS can showcase a sustainability offering built around workload orchestration and operational efficiency (SaaS-style product).
- Offers enterprise features: cost and carbon reporting, scheduling optimizations, and agentic automation to reduce OPEX and carbon footprint.
- Serve as a prototype for integration with enterprise job schedulers or cloud cost optimization products.

## Limitations
- ResourceManager is currently a demo model: single-concurrency per device, hour-level slots, in-memory state, no persistence, and no multi-resource constraint (GPU memory, CPU cores).
- LLM integration relies on Groq SDK and requires careful prompt engineering and validation; naive LLM outputs may need stronger parsing.
- No production-grade concurrency control, distributed locking, or DB persistence for reservations.
- No advanced scheduler (bin-packing, ILP-based optimization) implemented yet.

## Assumptions
- Workloads can be reasonably represented with coarse duration and utilization estimates.
- Hour-level scheduling granularity is acceptable for demonstration.
- Demo hardware specs approximate relative differences (not exact production power curves).
- The orchestrator runs as a single process (or Streamlit session); multi-process safety is out-of-scope for the prototype.

## Future scope
- Add device capacities (multi-concurrency), resource vectors (gpus, gpu_mem, cpu_cores), and constraints-based placement.
- Add persistence and distributed locking (Redis/Postgres) for multi-scheduler environments.
- Implement a capacity-aware optimizer (ILP/MIP) balancing cost, carbon, and SLA constraints.
- Add preemption, queuing, backfilling, and priority handling.
- Add stricter LLM response validation (Pydantic schemas) and a friendly prompt editor UI.

## Project Setup & Environment
### Requirements
- macOS (tested here), Python 3.11+ (3.12 recommended)
- Git
- Virtual environment (venv)

### Quick Start
1. Clone the repo and cd into project:
```bash
cd /path/to/your/workspace
```
2. Create and activate a venv (recommended):
```bash
python -m venv .venv
source .venv/bin/activate
```
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. (Optional) Add your Groq API key to enable LLM planner:
```bash
# edit .env or export in shell
export GROQ_API_KEY="gsk-..."
```
5. Run the Streamlit dashboard:
```bash
streamlit run app.py
```
6. Open the UI:
```
http://localhost:8501
```

## Running Tests
```bash
source .venv/bin/activate
PYTHONPATH=. pytest -q
```

## File Layout (key files)
- `app.py` — Streamlit dashboard (UI entrypoint)
- `src/core/resource_manager.py` — Resource manager
- `src/core/strategist.py` — Deterministic strategist
- `src/core/llm_agent.py` — Groq-enabled LLM planner (optional)
- `src/utils/` — calculators, classifiers
- `tests/` — unit tests
- `requirements.txt` — dependencies

## Contact & License
- Project for AMD x TCS Hackathon 2026
- License: MIT (adjust as needed)

---

*Generated: 17 June 2026*
