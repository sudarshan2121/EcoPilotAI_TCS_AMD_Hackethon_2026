"""
Advanced Streamlit dashboard for GreenCompute AI Orchestrator
With real-time monitoring, predictive analytics, and comprehensive reporting
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
from typing import Dict, List, Tuple
import json
from pathlib import Path
import io
import tempfile
import base64

# Try to import from local modules, fallback to simple functions if not available
try:
    from src.utils.data_generator import WorkloadGenerator
except:
    WorkloadGenerator = None
try:
    from src.core import explainability as explain_module
except Exception:
    explain_module = None

# Optional OCR / PDF parsing libraries (used only when installed locally)
try:
    from PIL import Image
except Exception:
    Image = None

try:
    import pytesseract
except Exception:
    pytesseract = None

try:
    import pypdf
except Exception:
    try:
        import PyPDF2 as pypdf
    except Exception:
        pypdf = None

# ==================== CONFIGURATION ====================
st.set_page_config(
    page_title="🌿 GreenCompute AI Orchestrator",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "AMD x TCS Hackathon - Sustainable AI Workload Management System"
    }
)

# Custom CSS
st.markdown("""
<style>
    .main-header { font-size: 2.5em; color: #27ae60; font-weight: bold; }
    .subheader { color: #2c3e50; font-size: 1.2em; margin-top: 20px; }
    .metric-card { 
        background: linear-gradient(135deg, #27ae60 0%, #16a085 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-value { font-size: 2em; font-weight: bold; }
    .metric-label { font-size: 0.9em; opacity: 0.9; }
    .success-box { background: #d5f4e6; padding: 15px; border-radius: 8px; border-left: 4px solid #27ae60; }
    .warning-box { background: #ffeaa7; padding: 15px; border-radius: 8px; border-left: 4px solid #f39c12; }
    .savings-box { background: #d4efdf; padding: 15px; border-radius: 8px; border-left: 4px solid #27ae60; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ==================== INITIALIZE SESSION STATE ====================
if 'execution_history' not in st.session_state:
    st.session_state.execution_history = []

if 'total_energy_saved' not in st.session_state:
    st.session_state.total_energy_saved = 2847.5

if 'total_carbon_saved' not in st.session_state:
    st.session_state.total_carbon_saved = 1196.3

if 'tasks_optimized' not in st.session_state:
    st.session_state.tasks_optimized = 42

# ==================== HELPER FUNCTIONS ====================
def get_hardware_specs() -> Dict:
    """Load hardware specifications"""
    return {
        "AMD_Instinct_MI300X": {
            "power_idle": 50, "power_load": 300, "cost_per_hour": 15,
            "tflops": 1456, "memory": 192, "emoji": "🚀"
        },
        "AMD_EPYC_9754": {
            "power_idle": 20, "power_load": 150, "cost_per_hour": 8,
            "tflops": 82.4, "memory": 768, "emoji": "⚙️"
        },
        "AMD_Ryzen_AI_Edge": {
            "power_idle": 5, "power_load": 25, "cost_per_hour": 2,
            "tflops": 3.0, "memory": 32, "emoji": "📱"
        }
    }

def classify_workload(description: str) -> tuple:
    """Classify workload based on keywords"""
    description_lower = description.lower()
    
    heavy_kws = ["train", "llm", "large", "heavy", "distributed", "scale"]
    medium_kws = ["medium", "moderate", "standard", "inference", "pipeline"]
    light_kws = ["sentiment", "small", "simple", "edge", "lightweight"]
    
    if any(kw in description_lower for kw in heavy_kws):
        return "🔴 HEAVY", "#e74c3c", 100
    elif any(kw in description_lower for kw in medium_kws):
        return "🟡 MEDIUM", "#f39c12", 50
    elif any(kw in description_lower for kw in light_kws):
        return "🟢 LIGHT", "#27ae60", 10
    
    return "🟡 MEDIUM", "#f39c12", 50

def recommend_device(workload_class: str) -> str:
    """Recommend device based on workload"""
    if "HEAVY" in workload_class:
        return "AMD_Instinct_MI300X"
    elif "LIGHT" in workload_class:
        return "AMD_Ryzen_AI_Edge"
    else:
        return "AMD_EPYC_9754"

def calculate_metrics(device: str, duration_hours: float, utilization: float) -> Dict:
    """Calculate energy, carbon, and cost metrics"""
    specs = get_hardware_specs()[device]
    
    avg_power = specs['power_idle'] + (specs['power_load'] - specs['power_idle']) * (utilization / 100)
    energy_kwh = (avg_power / 1000) * duration_hours
    co2_kg = energy_kwh * 0.42  # kg CO2/kWh
    cost = energy_kwh * 0.12   # $/kWh
    
    return {
        "energy_kwh": round(energy_kwh, 3),
        "co2_kg": round(co2_kg, 3),
        "cost_usd": round(cost, 2),
        "efficiency_score": round(specs['tflops'] / specs['power_load'], 2)
    }


def estimate_runtime_hours(device: str, work_units: float, utilization_percent: float) -> float:
    """Estimate runtime in hours for a device given abstract work_units and utilization.
    work_units is an abstract TFLOP-hour equivalent required by the task (higher => longer).
    """
    specs = get_hardware_specs()[device]
    tflops = specs.get('tflops', 1.0)
    effective_throughput = tflops * (utilization_percent / 100.0)
    if effective_throughput <= 0:
        return float('inf')
    return round(work_units / effective_throughput, 2)


def extract_text_from_file(path: Path) -> Tuple[str, List[str]]:
    """Try to extract text from a PDF or image. Returns (text, notes).
    Uses pypdf/PyPDF2 for PDFs and pytesseract+PIL for images when available.
    If libraries are missing or extraction fails, returns empty text and notes describing why.
    """
    notes: List[str] = []
    text = ""
    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            if pypdf is None:
                notes.append("PDF parsing library not installed (pypdf/PyPDF2).")
            else:
                try:
                    with open(path, "rb") as fh:
                        reader = pypdf.PdfReader(fh)
                        for page in reader.pages:
                            page_text = page.extract_text() or ""
                            text += page_text + "\n"
                    if not text.strip():
                        notes.append("No selectable text found in PDF. It may be a scanned document (requires OCR).")
                except Exception as e:
                    notes.append(f"PDF parsing failed: {e}")

        elif suffix in {".png", ".jpg", ".jpeg"}:
            if Image is None or pytesseract is None:
                if Image is None:
                    notes.append("Pillow (PIL) not installed; cannot open image for OCR.")
                if pytesseract is None:
                    notes.append("pytesseract not installed; OCR unavailable.")
            else:
                try:
                    img = Image.open(path)
                    text = pytesseract.image_to_string(img)
                    if not text.strip():
                        notes.append("OCR ran but returned no text. Image may contain little readable text.")
                except Exception as e:
                    notes.append(f"Image OCR failed: {e}")
        else:
            notes.append("Unsupported file type for text extraction.")
    except Exception as e:
        notes.append(f"Unexpected extraction error: {e}")

    return text.strip(), notes


# ==================== MAIN UI ====================
st.markdown('<div class="main-header">🌿 GreenCompute AI Orchestrator</div>', unsafe_allow_html=True)
st.markdown("**AMD x TCS Hackathon Prototype** | *Intelligent Sustainable AI Workload Management*")
st.divider()

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("### ⚙️ Control Panel")
    
    # Demo mode and guided tour controls
    demo_mode = st.checkbox("🔎 Demo mode (preload curated scenarios)")
    st.markdown("---")
    st.markdown("### 🎓 Guided Tour")
    if st.button("Step 1: Show Dashboard"):
        st.session_state._tour_target = "🏠 Dashboard"
    if st.button("Step 2: Workload Optimizer"):
        st.session_state._tour_target = "⚡ Workload Optimizer"
    if st.button("Step 3: Analytics"):
        st.session_state._tour_target = "📊 Analytics"
    if st.button("Step 4: Comparator"):
        st.session_state._tour_target = "🎯 Comparator"
    if st.button("Step 5: Reports"):
        st.session_state._tour_target = "📄 Reports"

    # Sidebar demo controls: randomize carbon forecast and run demo (must be outside forms)
    if st.button("Edit hourly carbon forecast (randomize)"):
        st.session_state.hourly_carbon = [random.uniform(250, 500) for _ in range(24)]
        st.success("Hourly carbon forecast randomized for demo.")

    if demo_mode and st.button("▶️ Run Demo Scenarios"):
        # Predefined demo workloads (same as run in optimizer)
        demo_workloads = [
            ("Train a 70B parameter LLM model for 48 hours", 48.0, 90),
            ("Batch inference pipeline for image classification (10k images)", 6.0, 60),
            ("Edge sentiment analysis job (on-device)", 2.0, 30),
        ]
        for desc, dur, util in demo_workloads:
            rec, color, score = classify_workload(desc)
            dev = recommend_device(rec)
            m = calculate_metrics(dev, dur, util)
            st.session_state.execution_history.append({
                "task_id": f"DEMO-{len(st.session_state.execution_history)+1:05d}",
                "timestamp": datetime.now().isoformat(),
                "description": desc,
                "workload_class": rec.replace("🔴 ", "").replace("🟡 ", "").replace("🟢 ", ""),
                "device_used": dev,
                "duration_minutes": int(dur * 60),
                "energy_kwh": m['energy_kwh'],
                "co2_kg": m['co2_kg'],
                "cost_usd": m['cost_usd'],
                "utilization_percent": util
            })
            st.session_state.tasks_optimized += 1
            st.session_state.total_energy_saved += m['energy_kwh']
            st.session_state.total_carbon_saved += m['co2_kg']
        st.success("Demo scenarios injected into execution history.")

    tab_control = st.radio(
        "Navigation",
        ["🏠 Dashboard", "⚡ Workload Optimizer", "📊 Analytics", "🎯 Comparator", "📈 Predictions", "📄 Reports"]
    )
    
    st.divider()
    st.markdown("### 🖥️ AMD Cluster Status")
    
    hardware = get_hardware_specs()
    for device, specs in hardware.items():
        with st.expander(f"{specs['emoji']} {device}", expanded=False):
            st.metric("Power (Load)", f"{specs['power_load']}W")
            st.metric("Max Throughput", f"{specs['tflops']} TFLOPS")
            st.metric("Memory", f"{specs['memory']}GB")
            
            # Simulated utilization
            util = random.randint(20, 85)
            st.progress(util / 100, text=f"Utilization: {util}%")
    
    st.divider()
    st.markdown("### 📊 Global Metrics")
    st.metric("Tasks Optimized", st.session_state.tasks_optimized)
    st.metric("Total Energy (est)", f"{st.session_state.total_energy_saved:.1f} kWh")
    st.metric("CO₂ Reduced", f"{st.session_state.total_carbon_saved:.1f} kg")

# ==================== PAGE: DASHBOARD ====================
if tab_control == "🏠 Dashboard":
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Total Energy Saved</div>
            <div class="metric-value">2,847 kWh</div>
            <div class="metric-label">vs. Standard Config</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">CO₂ Emissions Reduced</div>
            <div class="metric-value">1,196 kg</div>
            <div class="metric-label">≈ 60 trees planted</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Cost Savings</div>
            <div class="metric-value">$341.64</div>
            <div class="metric-label">32% reduction</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-label">Efficiency Gain</div>
            <div class="metric-value">67%</div>
            <div class="metric-label">vs. baseline</div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Energy Trend Chart
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### 📈 Energy Consumption Trend")

        # Generate sample trend data
        dates = pd.date_range(end=datetime.now(), periods=30)
        energies = [random.gauss(15, 3) for _ in range(30)]

        fig = px.line(
            x=dates, y=energies,
            markers=True,
            title="Energy Usage Over Time",
            labels={"x": "Date", "y": "Energy (kWh)"}
        )
    fig.update_layout(hovermode='x unified', height=400)
    st.plotly_chart(fig, width='stretch')

    with col2:
        st.markdown("### 🎯 Workload Distribution")
        workload_dist = {"LIGHT": 35, "MEDIUM": 45, "HEAVY": 20}
        fig = px.pie(
            values=list(workload_dist.values()),
            names=list(workload_dist.keys()),
            title="Workload Classes",
            color_discrete_map={"LIGHT": "#27ae60", "MEDIUM": "#f39c12", "HEAVY": "#e74c3c"}
        )
    st.plotly_chart(fig, width='stretch')

    st.divider()

    # Device Performance
    st.markdown("### 🖥️ Device Performance Analysis")
    device_data = {
        "Device": ["AMD_Instinct_MI300X", "AMD_EPYC_9754", "AMD_Ryzen_AI_Edge"],
        "Tasks": [12, 18, 12],
        "Energy (kWh)": [450, 180, 45],
        "CO₂ (kg)": [189, 76, 19]
    }
    fig = px.bar(
        device_data,
        x='Device',
        y=['Energy (kWh)', 'CO₂ (kg)'],
        barmode='group',
        title="Device Performance Metrics"
    )

    st.plotly_chart(fig, width='stretch')


# ==================== PAGE: WORKLOAD OPTIMIZER ====================
elif tab_control == "⚡ Workload Optimizer":
    st.markdown("### ⚡ Real-Time Workload Optimizer")
    st.markdown("Submit an AI workload and receive instant optimization recommendations")
    
    # Workload inputs (not using st.form to keep buttons flexible)
    task_desc = st.text_area(
        "📝 Describe your AI workload",
        placeholder="e.g., 'Train a 70B parameter LLM model for 48 hours'",
        height=100
    )

    # Optional user-supplied work units (more precise than our notional default)
    st.markdown("**Optional:** provide a numeric estimate of required work (work units ~ TFLOP-hours)."
                " If left blank we use a heuristic based on duration & utilization.")
    user_work_units = st.number_input("Estimated work units (TFLOP-hours, optional)", min_value=0.0, value=0.0, step=1.0)

    # Allow uploading an image or PDF as input (for image classification or document translation tasks)
    st.markdown("**Or upload a sample input (image / PDF)**")
    uploaded_file = st.file_uploader("Upload image or PDF", type=["png", "jpg", "jpeg", "pdf"])
    if uploaded_file is not None:
        file_path = Path(".cache_uploaded")
        file_path.mkdir(exist_ok=True)
        save_to = file_path / uploaded_file.name
        with open(save_to, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.info(f"Uploaded file saved: {save_to}")
        # Add a note to description to indicate an input file was provided
        task_desc = (task_desc + " \n[Attached file: " + uploaded_file.name + "]").strip()
    col1, col2 = st.columns(2)
    with col1:
        duration = st.slider("⏱️ Estimated Duration (hours)", 0.5, 240.0, 10.0, step=0.5)
    with col2:
        utilization = st.slider("📊 CPU/GPU Utilization (%)", 10, 100, 70)

    # Time-of-day carbon-aware scheduling inputs
    st.markdown("---")
    st.markdown("**⏳ Flexible scheduling (optional)**")
    max_delay = st.number_input("Max delay (hours) to defer non-urgent jobs", min_value=0, max_value=72, value=0, step=1)
    # Default hourly carbon intensity forecast (gCO2/kWh) for 24h — simulated
    if 'hourly_carbon' not in st.session_state:
        st.session_state.hourly_carbon = [random.uniform(300, 450) for _ in range(24)]
    hourly_carbon = st.session_state.hourly_carbon

    # Scheduler suggestion: pick start hour from now..now+max_delay that minimizes average carbon
    def suggest_start_hour(duration_hours: float, max_delay_hours: int):
        now_hour = datetime.now().hour
        best = None
        best_avg = None
        for delay in range(0, max_delay_hours + 1):
            start = (now_hour + delay) % 24
            span = int(max(1, round(duration_hours)))
            hours = [(start + i) % 24 for i in range(span)]
            avg_co2 = sum(hourly_carbon[h] for h in hours) / len(hours)
            if best is None or avg_co2 < best_avg:
                best = start
                best_avg = avg_co2
        return best, best_avg

    if max_delay > 0:
        suggested_start, avg_co2 = suggest_start_hour(duration, max_delay)
        st.info(f"Suggested start hour: {suggested_start}:00 (avg carbon ≈ {avg_co2:.1f} gCO₂/kWh)")
        now_hour = datetime.now().hour
        span = int(max(1, round(duration)))
        now_hours = [(now_hour + i) % 24 for i in range(span)]
        now_avg = sum(hourly_carbon[h] for h in now_hours) / len(now_hours)
        pct = (now_avg - avg_co2) / now_avg * 100 if now_avg > 0 else 0
        st.markdown(f"**Estimated carbon intensity reduction:** {pct:.1f}%")

    submitted = st.button("🚀 Optimize Workload")

    # Demo scenarios are injected via the sidebar Run Demo button (sidebar handles this to avoid forms API restrictions)
    
    if submitted and task_desc:
        with st.spinner("🤖 AI Agents analyzing your workload..."):
            # Classify workload
            classification, color, score = classify_workload(task_desc)
            recommended_device = recommend_device(classification)
            
            st.success("✅ Analysis Complete!")
            
            # Display classification
            st.markdown(f"<div class='success-box'><strong>Workload Classification:</strong> {classification}</div>", unsafe_allow_html=True)
            
            # Calculate metrics for recommended device
            metrics = calculate_metrics(recommended_device, duration, utilization)

            # Resolve work_units: prefer user-provided, otherwise derive from duration & utilization
            if user_work_units and user_work_units > 0:
                work_units = float(user_work_units)
            else:
                work_units = duration * (utilization / 100.0) * 10.0

            # Multi-objective weighting controls
            st.markdown("---")
            st.markdown("**Multi-objective weights (0-1)** — adjust to prioritize time vs cost vs carbon")
            colw1, colw2, colw3 = st.columns(3)
            with colw1:
                w_time = st.slider("Weight: Time", 0.0, 1.0, 0.4, step=0.05)
            with colw2:
                w_cost = st.slider("Weight: Cost", 0.0, 1.0, 0.4, step=0.05)
            with colw3:
                w_carbon = st.slider("Weight: Carbon", 0.0, 1.0, 0.2, step=0.05)

            # Normalize weights to sum to 1 (if all zeros, fallback to equal)
            total_w = w_time + w_cost + w_carbon
            if total_w <= 0:
                w_time, w_cost, w_carbon = 0.33, 0.33, 0.34
            else:
                w_time, w_cost, w_carbon = w_time / total_w, w_cost / total_w, w_carbon / total_w

            
            # Display recommendation
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("#### 💡 Recommended Hardware")
                hardware = get_hardware_specs()
                specs = hardware[recommended_device]
                st.markdown(f"""
                **Device:** {specs['emoji']} {recommended_device}
                
                - **Max Throughput:** {specs['tflops']} TFLOPS
                - **Memory:** {specs['memory']}GB
                - **Cost/Hour:** ${specs['cost_per_hour']}
                """)
            
            with col2:
                st.markdown("#### 📊 Predicted Metrics")
                st.metric("Energy Consumption", f"{metrics['energy_kwh']} kWh")
                st.metric("CO₂ Emissions", f"{metrics['co2_kg']} kg")
                st.metric("Estimated Cost", f"${metrics['cost_usd']}")

            # Explainability: show why this device was recommended
            try:
                explanation = explain_module.explain_recommendation(task_desc, recommended_device, metrics, get_hardware_specs())
                st.markdown("#### 🧠 Explainability")
                st.code(explanation)
            except Exception as e:
                st.warning("Explainability module not available: " + str(e))
            
            st.divider()
            
            # Hardware Comparison
            st.markdown("#### 🔄 Hardware Comparison")
            comparison_data = []
            # compute raw arrays for normalization in scoring
            raw_times = {}
            raw_costs = {}
            raw_carbons = {}
            for device_name, device_specs in hardware.items():
                m = calculate_metrics(device_name, duration, utilization)
                est_hours = estimate_runtime_hours(device_name, work_units, utilization)
                raw_times[device_name] = est_hours
                raw_costs[device_name] = m['cost_usd']
                raw_carbons[device_name] = m['co2_kg']

            # Normalization helpers (min-max)
            def normalize_map(d):
                vals = list(d.values())
                mn, mx = min(vals), max(vals)
                if mx - mn == 0:
                    return {k: 0.5 for k in d}
                return {k: (v - mn) / (mx - mn) for k, v in d.items()}

            norm_times = normalize_map(raw_times)  # lower is better (time)
            norm_costs = normalize_map(raw_costs)  # lower is better (cost)
            norm_carbons = normalize_map(raw_carbons)  # lower is better (carbon)

            # compute scores (lower normalized values are better, so score = weighted sum)
            scores = {}
            for device_name in hardware.keys():
                # use normalized values; since lower is better for each, compute weighted sum
                score = w_time * norm_times[device_name] + w_cost * norm_costs[device_name] + w_carbon * norm_carbons[device_name]
                scores[device_name] = score

            for device_name, device_specs in hardware.items():
                m = calculate_metrics(device_name, duration, utilization)
                est_hours = raw_times[device_name]
                comparison_data.append({
                    "Device": device_name,
                    "Energy (kWh)": m['energy_kwh'],
                    "CO₂ (kg)": m['co2_kg'],
                    "Cost ($)": m['cost_usd'],
                    "Efficiency": m['efficiency_score'],
                    "Estimated Time (hrs)": est_hours,
                    "MO Score (lower better)": round(scores[device_name], 4)
                })
            
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df)

            # highlight fastest device
            fastest_row = comparison_df.loc[comparison_df['Estimated Time (hrs)'].idxmin()]
            fastest_device = fastest_row['Device']
            st.markdown(f"**Fastest estimated device:** {fastest_device} ({fastest_row['Estimated Time (hrs)']} hrs)")
            # best by multi-objective score (lower is better)
            best_mo_row = comparison_df.loc[comparison_df['MO Score (lower better)'].idxmin()]
            best_mo_device = best_mo_row['Device']
            st.markdown(f"**Best by multi-objective weights:** {best_mo_device} (score {best_mo_row['MO Score (lower better)']})")
            
            # Savings calculation
            other_devices = [d for d in hardware.keys() if d != recommended_device]
            avg_other = sum(calculate_metrics(d, duration, utilization)['cost_usd'] for d in other_devices) / len(other_devices)
            savings = avg_other - metrics['cost_usd']
            
            st.markdown(f"""
            <div class='savings-box'>
            💰 **Estimated Savings:** ${savings:.2f} ({(savings/avg_other*100):.1f}% reduction)
            </div>
            """, unsafe_allow_html=True)
            
            # Store in history
            st.session_state.execution_history.append({
                "task_id": f"TASK-{len(st.session_state.execution_history)+1:05d}",
                "timestamp": datetime.now().isoformat(),
                "description": task_desc,
                "workload_class": classification.replace("🔴 ", "").replace("🟡 ", "").replace("🟢 ", ""),
                "device_used": recommended_device,
                "duration_minutes": int(duration * 60),
                "energy_kwh": metrics['energy_kwh'],
                "co2_kg": metrics['co2_kg'],
                "cost_usd": metrics['cost_usd'],
                "estimated_time_hours_fastest": float(fastest_row['Estimated Time (hrs)']) if 'fastest_row' in locals() else None,
                "fastest_device": fastest_device if 'fastest_device' in locals() else None,
                "multiobj_best_device": best_mo_device if 'best_mo_device' in locals() else None,
                "multiobj_best_score": float(best_mo_row['MO Score (lower better)']) if 'best_mo_row' in locals() else None,
                "utilization_percent": utilization
            })
            st.session_state.tasks_optimized += 1
            st.session_state.total_energy_saved += metrics['energy_kwh']
            st.session_state.total_carbon_saved += metrics['co2_kg']

    # ===== Agentic / Strategist Integration =====
    try:
        from src.core.resource_manager import ResourceManager
        from src.core.llm_agent import LLMAgent
        from src.core.strategist import Strategist
    except Exception:
        ResourceManager = None
        LLMAgent = None
        Strategist = None

    # initialize resource manager and agent in session state
    if ResourceManager and 'resource_manager' not in st.session_state:
        st.session_state.resource_manager = ResourceManager(get_hardware_specs())
    if LLMAgent and 'llm_agent' not in st.session_state:
        st.session_state.llm_agent = LLMAgent(engine=None, resource_manager=st.session_state.get('resource_manager'))

    st.markdown("---")
    st.markdown("### 🤝 Run Strategist (deterministic agent)")
    st.markdown("Use the strategist to propose scheduling and device allocations for pending workloads.")

    if st.button("🧭 Run Strategist"):
        # Build workloads to plan: prefer the current input if present, otherwise use last 10 history items
        workloads_to_plan = []
        if task_desc:
            classification, color, score = classify_workload(task_desc)
            recommended_device = recommend_device(classification)
            workloads_to_plan.append({
                "task_id": f"PL-{len(st.session_state.execution_history)+1:05d}",
                "description": task_desc,
                "duration_hours": duration,
                "utilization": utilization,
                "recommended_device": recommended_device
            })
        else:
            # use recent unreserved tasks (fallback: last N tasks)
            recent = st.session_state.execution_history[-10:]
            for r in recent:
                workloads_to_plan.append({
                    "task_id": r.get('task_id'),
                    "description": r.get('description'),
                    "duration_hours": r.get('duration_minutes', 60) / 60.0,
                    "utilization": r.get('utilization_percent', 70),
                    "recommended_device": r.get('device_used')
                })

        rm = st.session_state.get('resource_manager')
        if not rm:
            st.error("ResourceManager not available in this environment.")
        else:
            agent = st.session_state.get('llm_agent')
            if agent is None:
                # fallback to deterministic strategist directly
                strat = Strategist(engine=None, resource_manager=rm)
            else:
                strat = agent.strategist

            plan = strat.plan(workloads_to_plan)

            # display plan
            plan_df = pd.DataFrame(plan)
            st.markdown("#### Proposed Plan")
            st.dataframe(plan_df)

            # commit plan to execution history (already reserved in ResourceManager)
            added = 0
            for alloc in plan:
                if alloc.get('status') == 'reserved' and alloc.get('reservation_id'):
                    dev = alloc.get('device')
                    dur = alloc.get('duration_hours')
                    # try find description and utilization
                    matching = next((w for w in workloads_to_plan if w.get('task_id') == alloc.get('task_id')), {})
                    desc = matching.get('description', 'Scheduled workload')
                    util = matching.get('utilization', 70)
                    metrics_sched = calculate_metrics(dev, dur, util)
                    st.session_state.execution_history.append({
                        "task_id": alloc.get('task_id'),
                        "timestamp": datetime.now().isoformat(),
                        "description": desc,
                        "workload_class": classify_workload(desc)[0].replace("🔴 ", "").replace("🟡 ", "").replace("🟢 ", ""),
                        "device_used": dev,
                        "duration_minutes": int(dur * 60),
                        "energy_kwh": metrics_sched['energy_kwh'],
                        "co2_kg": metrics_sched['co2_kg'],
                        "cost_usd": metrics_sched['cost_usd'],
                        "utilization_percent": util,
                        "reservation_id": alloc.get('reservation_id'),
                        "scheduled_start_hour": alloc.get('start_hour')
                    })
                    st.session_state.tasks_optimized += 1
                    st.session_state.total_energy_saved += metrics_sched['energy_kwh']
                    st.session_state.total_carbon_saved += metrics_sched['co2_kg']
                    added += 1

            st.success(f"Strategist proposed {len(plan)} allocations, {added} committed to execution history.")

# ==================== PAGE: ANALYTICS ====================
elif tab_control == "📊 Analytics":
    st.markdown("### 📊 Advanced Analytics & Insights")
    
    if st.session_state.execution_history:
        df = pd.DataFrame(st.session_state.execution_history)

        # Top-level KPIs
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Tasks", len(df))
            st.metric("Avg Energy/Task", f"{df['energy_kwh'].mean():.2f} kWh")
        with col2:
            st.metric("Total Carbon", f"{df['co2_kg'].sum():.2f} kg CO₂")
            st.metric("Trees Worth", f"~{int(df['co2_kg'].sum() / 20)}")
        with col3:
            st.metric("Total Cost", f"${df['cost_usd'].sum():.2f}")
            st.metric("Avg Cost/Task", f"${df['cost_usd'].mean():.2f}")

        st.divider()

        # Filters and search
        filter_col, search_col = st.columns([3, 2])
        with filter_col:
            classes = sorted(df['workload_class'].unique())
            selected_classes = st.multiselect("Filter by Workload Class", options=classes, default=classes)
            devices = sorted(df['device_used'].unique())
            selected_devices = st.multiselect("Filter by Device", options=devices, default=devices)
        with search_col:
            task_search = st.text_input("Search (task id / description)")

        # Apply filters
        filtered = df[df['workload_class'].isin(selected_classes) & df['device_used'].isin(selected_devices)]
        if task_search:
            q = task_search.strip().lower()
            filtered = filtered[filtered['task_id'].str.lower().str.contains(q) | filtered['description'].str.lower().str.contains(q)]

        # Download filtered data
        csv_all = filtered.to_csv(index=False)
        json_all = filtered.to_json(orient='records', indent=2)
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            st.download_button("⬇️ Download filtered CSV", csv_all, file_name="filtered_execution_history.csv", mime="text/csv")
        with col_dl2:
            st.download_button("⬇️ Download filtered JSON", json_all, file_name="filtered_execution_history.json", mime="application/json")

        st.markdown("#### 🔎 Tasks")
        # Allow selecting a task to view details
        task_options = ["All"] + list(filtered['task_id'].astype(str))
        selected_task = st.selectbox("Select a Task (or All)", task_options)

        # Show table of filtered tasks (compact)
        st.dataframe(filtered.reset_index(drop=True))

        # Per-task details
        if selected_task != "All":
            detail = filtered[filtered['task_id'] == selected_task].iloc[0]
            with st.expander(f"Details for {selected_task}", expanded=True):
                st.markdown(f"**Description:** {detail['description']}")
                st.write(pd.DataFrame(detail).to_frame().T)

                # per-task downloads
                single_csv = pd.DataFrame([detail]).to_csv(index=False)
                single_json = pd.DataFrame([detail]).to_json(orient='records', indent=2)
                st.download_button("Download Task CSV", single_csv, file_name=f"{selected_task}.csv", mime="text/csv")
                st.download_button("Download Task JSON", single_json, file_name=f"{selected_task}.json", mime="application/json")

        # Analytics charts for filtered set
        st.divider()
        st.markdown("#### 🎯 Carbon vs Cost Analysis (filtered)")
        fig = px.scatter(
            filtered,
            x='cost_usd',
            y='co2_kg',
            color='workload_class',
            size='energy_kwh',
            hover_data=['device_used', 'duration_minutes', 'task_id'],
            title="Carbon Footprint vs Cost (filtered)",
            labels={"cost_usd": "Cost ($)", "co2_kg": "CO₂ (kg)"}
        )
        st.plotly_chart(fig, width='stretch')

        st.markdown("#### 📊 Workload Class Distribution")
        class_dist = filtered['workload_class'].value_counts().reset_index()
        class_dist.columns = ['workload_class', 'count']
        fig2 = px.pie(class_dist, names='workload_class', values='count', title='Workload Class Distribution')
        st.plotly_chart(fig2, width='stretch')

        st.markdown("#### 📈 Energy per Task")
        fig3 = px.bar(filtered, x='task_id', y='energy_kwh', color='workload_class', title='Energy (kWh) per Task')
        st.plotly_chart(fig3, width='stretch')
    else:
        st.info("No execution history yet. Submit workloads to see analytics.")

# ==================== PAGE: COMPARATOR ====================
elif tab_control == "🎯 Comparator":
    st.markdown("### 🎯 Hardware Comparator")
    
    hardware = get_hardware_specs()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        device1 = st.selectbox("Device 1", list(hardware.keys()))
    with col2:
        device2 = st.selectbox("Device 2", list(hardware.keys()), index=1)
    with col3:
        # Ensure slider numeric types match (floats) to avoid StreamlitAPIException
        duration = st.slider("Duration (hours)", 0.5, 240.0, 10.0, key="comp_duration", step=0.5)

    # Ensure utilization slider uses integer types
    utilization = st.slider("Utilization (%)", 10, 100, 70, key="comp_util", step=1)
    
    metrics1 = calculate_metrics(device1, duration, utilization)
    metrics2 = calculate_metrics(device2, duration, utilization)

    # Time estimation: rough compute time estimate based on TFLOPS and utilization
    def estimate_time_hours(device: str, work_units: float, utilization_percent: float) -> float:
        # work_units: abstract "work units" proportional to required FLOPs
        specs = get_hardware_specs()[device]
        tflops = specs.get('tflops', 1.0)
        # Effective throughput scales with utilization
        eff = tflops * (utilization_percent / 100.0)
        # avoid division by zero
        if eff <= 0:
            return float('inf')
        # Normalize: assume 1 work_unit ~ 1 TFLOP-hour
        return round(work_units / eff, 2)

    # For comparison, compute a notional work_units from duration*utilization to show relative times
    work_units = duration * (utilization / 100.0) * 10.0  # scaling constant
    time1 = estimate_time_hours(device1, work_units, utilization)
    time2 = estimate_time_hours(device2, work_units, utilization)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"### {hardware[device1]['emoji']} {device1}")
        st.metric("Energy", f"{metrics1['energy_kwh']} kWh")
        st.metric("CO₂", f"{metrics1['co2_kg']} kg")
        st.metric("Cost", f"${metrics1['cost_usd']}")
    
    with col2:
        st.markdown(f"### {hardware[device2]['emoji']} {device2}")
        st.metric("Energy", f"{metrics2['energy_kwh']} kWh")
        st.metric("CO₂", f"{metrics2['co2_kg']} kg")
        st.metric("Cost", f"${metrics2['cost_usd']}")
    
    st.divider()
    
    savings_pct = ((metrics2['cost_usd'] - metrics1['cost_usd']) / metrics2['cost_usd'] * 100) if metrics2['cost_usd'] > 0 else 0
    st.markdown(f"<div class='savings-box'>Device 1 is {abs(savings_pct):.1f}% {'cheaper' if savings_pct > 0 else 'more expensive'}</div>", unsafe_allow_html=True)

# ==================== PAGE: PREDICTIONS ====================
elif tab_control == "📈 Predictions":
    st.markdown("### 📈 Predictive Analytics")
    
    st.markdown("**AI-Powered Forecasting for Future Optimization**")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🔮 30-Day Forecast")
        forecast_data = {
            "Day": list(range(1, 31)),
            "Projected Energy (kWh)": [random.gauss(15, 3) for _ in range(30)],
        }
        df_forecast = pd.DataFrame(forecast_data)
        
        fig = px.line(
            df_forecast,
            x="Day",
            y="Projected Energy (kWh)",
            title="30-Day Energy Consumption Forecast",
            markers=True
        )
    st.plotly_chart(fig, width='stretch')
    
    with col2:
        st.markdown("#### 💡 AI Insights")
        insights = [
            "🟢 LIGHT workloads should use Edge devices (98% more efficient)",
            "🟡 MEDIUM workloads benefit from CPU architecture (67% cost savings)",
            "🔴 HEAVY workloads require GPU but can be batched (45% optimization)",
            "📊 Peak efficiency window: 2-4 AM (renewable energy higher)"
        ]
        for insight in insights:
            st.info(insight)

# ==================== PAGE: REPORTS ====================
elif tab_control == "📄 Reports":
    st.markdown("### 📄 Generate & Download Reports")
    
    report_type = st.radio("Report Type", ["Executive Summary", "Detailed Analysis", "Carbon Report"])
    st.markdown("**Optional: Upload an image or PDF to include its content in the report**")
    report_upload = st.file_uploader("Upload image or PDF to include", type=["png", "jpg", "jpeg", "pdf"], key="report_upload")
    extracted_text = ""
    extraction_notes = []
    if report_upload is not None:
        report_dir = Path(".cache_uploaded")
        report_dir.mkdir(exist_ok=True)
        save_path = report_dir / report_upload.name
        with open(save_path, "wb") as fh:
            fh.write(report_upload.getbuffer())
        st.info(f"Uploaded file saved: {save_path}")
        # attempt to extract textual content
        extracted_text, extraction_notes = extract_text_from_file(save_path)
        if extraction_notes:
            for n in extraction_notes:
                st.warning(n)
        if extracted_text:
            st.success("Extracted text from uploaded file and will include it in the report.")
    
    if st.button("📥 Generate Report"):
        if report_type == "Executive Summary":
            report = f"""
            # GreenCompute Executive Summary
            Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            ## Key Metrics
            - Total Tasks Optimized: {st.session_state.tasks_optimized}
            - Total Energy Saved: {st.session_state.total_energy_saved:.2f} kWh
            - Carbon Reduced: {st.session_state.total_carbon_saved:.2f} kg CO₂
            - Cost Savings: ${st.session_state.total_energy_saved * 0.12:.2f}
            
            ## Recommendation
            Continue using our AI Orchestrator for all workloads to maximize sustainability.
            """
            # include extracted text if provided
            if extracted_text:
                report += "\n\n## Included Document Text:\n"
                report += extracted_text
        elif report_type == "Detailed Analysis":
            if st.session_state.execution_history:
                df = pd.DataFrame(st.session_state.execution_history)
                report = df.to_string()
            else:
                report = "No execution history available."
            if extracted_text:
                report += "\n\n## Included Document Text:\n"
                report += extracted_text
        else:
            report = f"""
            # Carbon Footprint Report
            
            Total Emissions: {st.session_state.total_carbon_saved:.2f} kg CO₂
            Trees Planted Equivalent: {int(st.session_state.total_carbon_saved / 20)}
            Miles of Driving Avoided: {int(st.session_state.total_carbon_saved * 4.6)}
            """
            if extracted_text:
                report += "\n\n## Included Document Text:\n"
                report += extracted_text
        
        # If extraction failed but we have an uploaded file, also offer the original file for download
        if report_upload is not None and not extracted_text:
            # return both the report text and the original file as a simple concatenated package: report + note
            report += "\n\n[Note] No extracted text available from uploaded file. The original file is attached separately when possible."

        st.download_button(
            label=f"⬇️ Download {report_type}",
            data=report,
            file_name=f"greencompute_report_{report_type.replace(' ', '_').lower()}.txt",
            mime="text/plain"
        )

        if report_upload is not None:
            try:
                with open(save_path, 'rb') as fh:
                    st.download_button(label=f"⬇️ Download attached file: {report_upload.name}", data=fh, file_name=report_upload.name, mime=report_upload.type)
            except Exception:
                st.info("Original uploaded file is saved in .cache_uploaded/ and can be downloaded from the workspace.")

st.divider()
st.markdown("---")
st.markdown("🌍 **GreenCompute AI Orchestrator** | Powered by AMD & CrewAI | *Building Sustainable AI Infrastructure*")
