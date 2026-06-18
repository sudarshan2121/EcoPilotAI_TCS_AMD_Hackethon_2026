"""
Simple explainability helper for recommendations.
Generates human-readable explanations based on workload and device specs.
"""
from typing import Dict


def explain_recommendation(workload_desc: str, device: str, metrics: Dict, specs: Dict) -> str:
    s = specs.get(device, {})
    lines = []
    lines.append(f"Recommendation summary for device: {device}")
    if s.get('emoji'):
        lines.append(f"Device emoji: {s.get('emoji')}")

    # Workload suitability
    desc = workload_desc.lower() if workload_desc else "(no description)"
    if any(k in desc for k in ["train", "llm", "large", "distributed"]):
        lines.append("Reason: This is a heavy training workload. Large accelerators with high TFLOPS are preferred for throughput.")
    elif any(k in desc for k in ["inference", "infer", "batch", "image"]):
        lines.append("Reason: This workload benefits from high throughput and memory; GPUs or high-core CPUs are suitable.")
    elif any(k in desc for k in ["edge", "sentiment", "on-device"]):
        lines.append("Reason: Edge devices are preferred for low-latency, low-power inference tasks.")
    else:
        lines.append("Reason: Balanced workload; the recommendation balances energy, cost and efficiency.")

    # Metrics based explanation
    if metrics:
        lines.append("Predicted metrics:")
        lines.append(f" - Energy: {metrics.get('energy_kwh')} kWh")
        lines.append(f" - CO₂: {metrics.get('co2_kg')} kg")
        lines.append(f" - Cost: ${metrics.get('cost_usd')}")

    # Device strengths
    lines.append("Device strengths:")
    if s.get('tflops'):
        lines.append(f" - Peak TFLOPS: {s.get('tflops')} TFLOPS (higher is faster for compute-intense tasks)")
    if s.get('memory'):
        lines.append(f" - Memory: {s.get('memory')} GB (important for large models & datasets)")

    # Efficiency statement
    eff = metrics.get('efficiency_score') if metrics else None
    if eff:
        lines.append(f"Efficiency score (TFLOPS per Watt): {eff}")

    lines.append("Recommendation confidence: Deterministic heuristics + simple cost/carbon model used. For formal SLA-critical scheduling, run capacity-aware optimization and validate on production telemetry.")

    return "\n".join(lines)
