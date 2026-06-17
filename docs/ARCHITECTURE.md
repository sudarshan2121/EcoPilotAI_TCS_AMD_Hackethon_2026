┌─────────────────────────────┐
│       Streamlit UI          │
│ Dashboard / Optimizer       │
│ Analytics / Reports         │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────────────┐
│    Orchestration Engine     │
└───────┬─────────┬───────────┘
        │         │
        ▼         ▼
┌────────────┐ ┌──────────────┐
│ Resource   │ │ Strategist   │
│ Manager    │ │ Rule Engine  │
└─────┬──────┘ └──────┬───────┘
      │               │
      └──────┬────────┘
             ▼
     ┌───────────────┐
     │ AMD Hardware  │
     │ MI300X / EPYC │
     │ Ryzen AI      │
     └───────────────┘

             ▲
             │
      ┌─────────────┐
      │ Groq LLM    │
      │ Planner     │
      └─────────────┘

             ▲
             │
 ┌─────────────────────────┐
 │ Utilities Layer         │
 │ • Workload Classifier   │
 │ • Cost Calculator       │
 │ • Carbon Calculator     │
 │ • Data Generator        │
 └─────────────────────────┘

             ▲
             │
 ┌─────────────────────────┐
 │ Config & Persistence    │
 │ hardware.yaml           │
 │ execution_history.json  │
 │ Redis / PostgreSQL      │
 └─────────────────────────┘