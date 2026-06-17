# Architecture Diagram — GreenCompute AI Orchestrator

Below is a high-level architecture diagram for the GreenCompute AI Orchestrator. The diagram is provided in Mermaid format so you can view/edit it in VS Code, GitHub, or render it to an image.

---

```mermaid
flowchart TD
  subgraph Users
    U[Operator / Demo User]
  end

  subgraph UI[Streamlit Dashboard]
    A[app.py - Streamlit UI]
  end

  subgraph Orchestration[Orchestration Backend]
    Engine[src/core/engine.py]\n(Orchestration Engine)
    RM[src/core/resource_manager.py]\n(Resource Manager)
    Strat[src/core/strategist.py]\n(Deterministic Strategist)
    LLM[src/core/llm_agent.py]\n(LLM Planner - Groq)
  end

  subgraph Utils[Utilities & Calculators]
    Calc[src/utils/calculator.py]\n(Energy/Cost/Carbon Calculators)
    Classif[src/utils/classifier.py]\n(Workload Classifier)
    DataGen[src/utils/data_generator.py]\n(Synthetic Demo Data)
  end

  subgraph Config[Config & Data]
    HW[config/hardware.yaml]\n(Hardware Specs)
    HISTORY[data/execution_history.json]\n(Execution History)
  end

  subgraph Infra[External Services & HW]
    GROQ[Groq API]
    AMD[AMD Cluster: MI300X / EPYC / Ryzen AI]
    DB[(Optional DB / Redis)]
  end

  U --> A
  A --> Engine
  Engine --> Calc
  Engine --> Classif
  Engine --> DataGen
  Engine --> RM
  RM --> AMD
  Strat --> RM
  Engine --> Strat
  LLM --> Engine
  LLM --> RM
  LLM --> GROQ
  A --> HW
  A --> HISTORY
  Engine --> DB
  A --> DB
  AMD --> DB

  click GROQ "https://groq.ai/docs" "Groq Docs"
```

---

## Diagram explanation

- Users interact with the Streamlit dashboard (`app.py`). The UI includes pages for Dashboard, Workload Optimizer, Analytics, Comparator, Predictions, and Reports.
- The Orchestration Engine (`src/core/engine.py`) is the core that coordinates workload analysis, recommendations, simulation, and scheduling.
- The Resource Manager (`src/core/resource_manager.py`) maintains device reservation state and availability checks. Strategist (`src/core/strategist.py`) creates deterministic plans and reserves slots via the Resource Manager.
- The optional `LLMAgent` (`src/core/llm_agent.py`) queries the Groq LLM (if `GROQ_API_KEY` is configured) to propose natural-language plans, parses JSON outputs, validates using the Resource Manager, and falls back to the Strategist on error.
- Utility modules (`src/utils/`) provide energy/cost/carbon calculators, workload classifiers, and demo data generation. Hardware specs live in `config/hardware.yaml`.
- Execution history and metrics are stored in-memory for the demo (`st.session_state`) and optionally saved to `data/` or an external DB/Redis for persistence in production.
- The ResourceManager reserves slots on AMD hardware (MI300X, EPYC, Ryzen AI Edge). For production, the RM should be extended to track capacities, resource vectors (GPU counts, memory), and be backed by a durable store with locking.

## How to render the Mermaid diagram as an image

- VS Code: install the "Markdown Preview Mermaid Support" or use the builtin preview (some versions support Mermaid). Open this file and use the Markdown preview.
- CLI: use `mmdc` (Mermaid CLI) to render to PNG/SVG. Example:

```bash
# install mermaid-cli globally (requires Node.js)
npm install -g @mermaid-js/mermaid-cli

# render
mmdc -i docs/ARCHITECTURE.md -o docs/ARCHITECTURE.png
```

- Online: paste the Mermaid code block into the Mermaid Live Editor (https://mermaid.live) and export PNG/SVG.

## Suggested next steps to evolve the architecture
- Replace in-memory RM with a Redis/Postgres-backed RM to support multi-process schedulers and persistence.
- Add a capacity manager for per-device concurrency and resource constraint matching (GPU memory, CPU cores).
- Implement a capacity-aware optimizer (ILP/MIP) as a microservice callable by the engine.
- Add observability: telemetry pipeline that exports resource utilization, job success/failures, and cost/carbon metrics to a monitoring stack.

---

*File: `docs/ARCHITECTURE.md`*
