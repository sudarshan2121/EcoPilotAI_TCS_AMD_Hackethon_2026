"""
API Documentation for GreenCompute AI Orchestrator
"""

# GreenCompute API Reference

## Core Modules

### 1. Energy Calculator (`src/utils/calculator.py`)

#### `EnergyCalculator.calculate_power_consumption()`
**Purpose**: Calculate energy consumption based on power and utilization

```python
from src.utils.calculator import EnergyCalculator

energy_kwh = EnergyCalculator.calculate_power_consumption(
    power_idle_w=50,        # Idle power in watts
    power_load_w=300,       # Max load power in watts
    utilization_percent=70, # Current utilization (0-100)
    duration_hours=2        # Duration in hours
)
# Returns: float (kWh)
```

#### `EnergyCalculator.calculate_carbon_footprint()`
**Purpose**: Calculate CO2 emissions for given energy

```python
co2_total, co2_grid, co2_renewable = EnergyCalculator.calculate_carbon_footprint(
    energy_kwh=10.0,           # Energy consumed
    renewable_percentage=20    # % renewable energy (0-100)
)
# Returns: Tuple[float, float, float] (kg CO2)
```

### 2. Workload Classifier (`src/utils/calculator.py`)

#### `WorkloadClassifier.classify_by_description()`
**Purpose**: Classify workload intensity from description

```python
classification = WorkloadClassifier.classify_by_description(
    description="Train a 70B LLM model"
)
# Returns: "LIGHT", "MEDIUM", or "HEAVY"
```

#### `WorkloadClassifier.recommend_hardware()`
**Purpose**: Get hardware recommendation

```python
device, rationale = WorkloadClassifier.recommend_hardware(
    workload_class="HEAVY",
    hardware_specs=specs_dict,
    optimize_for="balanced"  # "cost", "carbon", or "balanced"
)
# Returns: Tuple[str, Dict]
```

### 3. GreenCompute Engine (`src/core/engine.py`)

#### `GreenComputeEngine.optimize_workload()`
**Purpose**: Full optimization pipeline

```python
from src.core.engine import GreenComputeEngine

engine = GreenComputeEngine()
result = engine.optimize_workload(
    task_description="Train ResNet50 on 1M images",
    optimize_for="balanced",
    duration_minutes=120
)
# Returns: Dict with analysis, recommendation, metrics
```

### 4. CrewAI Agents (`src/agents/workload_agents.py`)

#### `WorkloadAnalysisAgents.analyze_workload()`
**Purpose**: Full AI-powered workload analysis

```python
from src.agents.workload_agents import WorkloadAnalysisAgents

agents = WorkloadAnalysisAgents(model="gpt-4o-mini")
analysis = agents.analyze_workload(
    task_description="Fine-tune BERT on medical data"
)
# Returns: Dict with agent analysis
```

## Data Structures

### Hardware Specification

```python
{
    "AMD_Instinct_MI300X": {
        "power_idle_w": 50,
        "power_load_w": 300,
        "energy_efficiency_ratio": 4.85,
        "cost_per_hour": 15.0,
        "capability": "High-End AI Training"
    }
}
```

### Optimization Result

```python
{
    "task_id": "TASK-00001",
    "task_description": "Train LLM",
    "analysis": {
        "workload_class": "HEAVY",
        "classification_confidence": 0.85
    },
    "recommendation": {
        "recommended_device": "AMD_Instinct_MI300X",
        "reason": "Best efficiency for heavy compute",
        "power_savings": "High throughput-to-power"
    },
    "device": "AMD_Instinct_MI300X",
    "execution_simulation": {
        "device": "AMD_Instinct_MI300X",
        "energy_kwh": 72.0,
        "co2_kg": 30.24,
        "cost_usd": 8.64,
        "power_specs": {
            "idle_w": 50,
            "load_w": 300,
            "efficiency_tflops_per_w": 4.85
        }
    }
}
```

## Usage Patterns

### Pattern 1: Simple Energy Calculation

```python
from src.utils.calculator import EnergyCalculator

# Calculate energy for a 2-hour workload on GPU at 70% utilization
energy = EnergyCalculator.calculate_power_consumption(
    power_idle_w=50,
    power_load_w=300,
    utilization_percent=70,
    duration_hours=2
)
co2, _, _ = EnergyCalculator.calculate_carbon_footprint(energy)
print(f"Energy: {energy} kWh, CO2: {co2} kg")
```

### Pattern 2: Hardware Comparison

```python
from src.utils.calculator import EnergyCalculator

hardware_specs = {
    "GPU": {"power_idle_w": 50, "power_load_w": 300},
    "CPU": {"power_idle_w": 20, "power_load_w": 150},
    "Edge": {"power_idle_w": 5, "power_load_w": 25}
}

results = EnergyCalculator.compare_hardware(
    hardware_specs,
    duration_hours=2,
    utilization_percent=70
)

for device, metrics in results.items():
    print(f"{device}: {metrics['energy_kwh']} kWh, ${metrics['cost_usd']}")
```

### Pattern 3: AI-Powered Analysis

```python
from src.agents.workload_agents import WorkloadAnalysisAgents
import os

os.environ["OPENAI_API_KEY"] = "sk-..."

agents = WorkloadAnalysisAgents()
result = agents.analyze_workload("Train 70B LLM")
print(result)
```

## Configuration

### Environment Variables

```bash
OPENAI_API_KEY=sk-...              # OpenAI API key
GROQ_API_KEY=gsk-...               # Groq API key (alternative)
LLM_MODEL=gpt-4o-mini              # LLM model to use
AGENT_VERBOSE=true                 # Enable verbose agent output
ENABLE_SIMULATION=true             # Enable simulation mode
```

### Config Files

#### `config/hardware.yaml`
- Define hardware cluster specifications
- Set power consumption parameters
- Configure cost models

#### `config/settings.py`
- Set optimization weights
- Configure thresholds
- Enable/disable features

## Error Handling

### Common Errors

**ImportError: No module named 'streamlit'**
```bash
pip install -r requirements.txt
```

**ValueError: Unknown device**
```python
# Ensure device name matches config/hardware.yaml
```

**OpenAI API Error**
```python
# Check OPENAI_API_KEY is set correctly
# or use GROQ_API_KEY instead
```

## Performance Optimization

### For Large Datasets

```python
# Use Groq instead of OpenAI for faster inference
os.environ["GROQ_API_KEY"] = "gsk-..."
agents = WorkloadAnalysisAgents(model="groq/llama3-70b-8192")
```

### Caching Results

```python
# Cache computations to avoid redundant calculations
import functools

@functools.lru_cache(maxsize=128)
def get_metrics(device, duration, utilization):
    return calculate_metrics(device, duration, utilization)
```

## Examples

### Complete Optimization Flow

```python
from src.core.engine import GreenComputeEngine

# Initialize
engine = GreenComputeEngine()

# Run complete optimization
result = engine.optimize_workload(
    task_description="Train ResNet on ImageNet",
    optimize_for="balanced",
    duration_minutes=480
)

# Access results
print(f"Recommended: {result['device']}")
print(f"Energy: {result['execution_simulation']['energy_kwh']} kWh")
print(f"Carbon: {result['execution_simulation']['co2_kg']} kg CO2")
print(f"Cost: ${result['execution_simulation']['cost_usd']}")

# Get aggregated stats
stats = engine.get_summary_stats()
print(f"Total saved: {stats['total_energy_kwh']} kWh")
```

---

## Support

For issues or questions, refer to the main README.md or check the `tests/` folder for usage examples.
