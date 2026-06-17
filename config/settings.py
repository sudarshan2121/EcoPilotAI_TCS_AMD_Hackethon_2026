"""
Global configuration and settings for GreenCompute AI Orchestrator
"""
import os
from pathlib import Path

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CONFIG_DIR = PROJECT_ROOT / "config"
SRC_DIR = PROJECT_ROOT / "src"

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

# Agent Configuration
AGENT_VERBOSE = os.getenv("AGENT_VERBOSE", "true").lower() == "true"
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "5"))
TIMEOUT_SECONDS = int(os.getenv("TIMEOUT_SECONDS", "60"))

# Simulation Configuration
ENABLE_SIMULATION = os.getenv("ENABLE_SIMULATION", "true").lower() == "true"
SIMULATION_SPEED = float(os.getenv("SIMULATION_SPEED", "1.0"))

# Performance Thresholds
HEAVY_WORKLOAD_THRESHOLD = 100  # TFLOPS
MEDIUM_WORKLOAD_THRESHOLD = 10   # TFLOPS
COST_OPTIMIZATION_WEIGHT = 0.6   # 60% cost, 40% carbon
CARBON_OPTIMIZATION_WEIGHT = 0.4

# Carbon Emissions Factors
CO2_PER_KWH_GRID_AVERAGE = 0.42  # kg CO2/kWh (US average)
CO2_PER_KWH_RENEWABLE = 0.05     # kg CO2/kWh (renewable energy)

# Thresholds for alerts
POWER_WARNING_THRESHOLD_W = 200
TEMPERATURE_WARNING_THRESHOLD_C = 80
UTILIZATION_WARNING_THRESHOLD = 0.95

# Feature Flags
ENABLE_PREDICTIVE_ANALYTICS = True
ENABLE_COST_OPTIMIZATION = True
ENABLE_CARBON_TRACKING = True
ENABLE_REAL_TIME_MONITORING = True
ENABLE_EXPORT_REPORTS = True

print(f"✅ Configuration loaded from {PROJECT_ROOT}")
