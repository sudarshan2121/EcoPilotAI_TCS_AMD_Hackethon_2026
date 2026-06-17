"""
Unit tests for GreenCompute calculator functions
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.utils.calculator import EnergyCalculator, WorkloadClassifier, MetricsAggregator


def test_energy_calculation():
    """Test energy consumption calculation"""
    energy = EnergyCalculator.calculate_power_consumption(
        power_idle_w=50,
        power_load_w=300,
        utilization_percent=70,
        duration_hours=2
    )
    
    # Expected: idle_power + (load - idle) * utilization_ratio * duration
    # 50 + (300-50)*0.7 = 50 + 175 = 225W average
    # 225W * 2 hours / 1000 = 0.45 kWh
    assert 0.44 <= energy <= 0.46, f"Expected ~0.45 kWh, got {energy}"
    print(f"✓ Energy calculation test passed: {energy} kWh")


def test_carbon_calculation():
    """Test carbon footprint calculation"""
    co2_total, co2_grid, co2_renewable = EnergyCalculator.calculate_carbon_footprint(
        energy_kwh=10.0,
        renewable_percentage=20
    )
    
    # Expected: 10 kWh * (0.42 * 0.8 + 0.05 * 0.2)
    # = 10 * (0.336 + 0.01) = 10 * 0.346 = 3.46 kg CO2
    assert 3.4 <= co2_total <= 3.5, f"Expected ~3.46 kg CO2, got {co2_total}"
    print(f"✓ Carbon calculation test passed: {co2_total} kg CO2")


def test_workload_classification():
    """Test workload classification by description"""
    
    # Heavy workload
    assert WorkloadClassifier.classify_by_description("Train a large LLM") == "HEAVY"
    
    # Medium workload
    assert WorkloadClassifier.classify_by_description("Run inference pipeline") == "MEDIUM"
    
    # Light workload
    assert WorkloadClassifier.classify_by_description("Small sentiment analysis") == "LIGHT"
    
    print("✓ Workload classification test passed")


def test_efficiency_score():
    """Test efficiency score calculation"""
    score = EnergyCalculator.calculate_efficiency_score(
        throughput_tflops=1456,
        power_load_w=300
    )
    
    # Expected: 1456 / 300 = 4.8533...
    assert 4.8 <= score <= 4.9, f"Expected ~4.85 TFLOPS/W, got {score}"
    print(f"✓ Efficiency score test passed: {score} TFLOPS/W")


def test_metrics_aggregation():
    """Test metrics aggregation"""
    executions = [
        {'energy_kwh': 10, 'co2_kg': 4.2, 'cost_usd': 1.2},
        {'energy_kwh': 20, 'co2_kg': 8.4, 'cost_usd': 2.4},
        {'energy_kwh': 15, 'co2_kg': 6.3, 'cost_usd': 1.8},
    ]
    
    summary = MetricsAggregator.calculate_summary_stats(executions)
    
    assert summary['total_tasks'] == 3
    assert summary['total_energy_kwh'] == 45
    assert summary['total_co2_kg'] == 18.9
    assert summary['total_cost_usd'] == 5.4
    
    print("✓ Metrics aggregation test passed")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*50)
    print("Running GreenCompute Unit Tests")
    print("="*50 + "\n")
    
    try:
        test_energy_calculation()
        test_carbon_calculation()
        test_workload_classification()
        test_efficiency_score()
        test_metrics_aggregation()
        
        print("\n" + "="*50)
        print("✅ All tests passed!")
        print("="*50 + "\n")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
