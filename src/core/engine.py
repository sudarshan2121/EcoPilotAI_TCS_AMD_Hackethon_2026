"""
Core orchestration engine combining agents and hardware optimization
"""
from typing import Dict, Tuple, List
import yaml
from pathlib import Path


class GreenComputeEngine:
    """Main orchestration engine for workload optimization"""
    
    def __init__(self):
        """Initialize the engine with hardware specs"""
        self.hardware_specs = self._load_hardware_specs()
        self.execution_history = []
        
    def _load_hardware_specs(self) -> Dict:
        """Load hardware specifications from YAML"""
        yaml_path = Path(__file__).parent.parent.parent / "config" / "hardware.yaml"
        with open(yaml_path, 'r') as f:
            config = yaml.safe_load(f)
        return config.get('hardware_cluster', {})
    
    def analyze_workload(self, task_description: str) -> Dict:
        """
        Analyze workload characteristics
        
        Returns classification and key metrics
        """
        from src.utils.calculator import WorkloadClassifier
        
        workload_class = WorkloadClassifier.classify_by_description(task_description)
        
        return {
            "workload_class": workload_class,
            "description": task_description,
            "classification_confidence": 0.85
        }
    
    def recommend_hardware(
        self,
        workload_analysis: Dict,
        optimize_for: str = "balanced"
    ) -> Tuple[str, Dict]:
        """
        Recommend optimal hardware for the workload
        
        Args:
            workload_analysis: Output from analyze_workload
            optimize_for: "cost", "carbon", or "balanced"
            
        Returns:
            Tuple of (device_name, recommendation_details)
        """
        from src.utils.calculator import WorkloadClassifier, EnergyCalculator
        
        workload_class = workload_analysis.get('workload_class', 'MEDIUM')
        device_name, recommendation = WorkloadClassifier.recommend_hardware(
            workload_class,
            self.hardware_specs,
            optimize_for
        )
        
        # Add energy comparison
        hardware_comparison = EnergyCalculator.compare_hardware(
            self.hardware_specs,
            duration_hours=2,  # Assume 2-hour average
            utilization_percent=70,
            renewable_percentage=20
        )
        
        return device_name, {
            **recommendation,
            "hardware_comparison": hardware_comparison,
            "optimization_strategy": optimize_for
        }
    
    def simulate_execution(
        self,
        device_name: str,
        duration_minutes: int = 60,
        utilization_percent: float = 70
    ) -> Dict:
        """
        Simulate execution and calculate metrics
        
        Returns energy, carbon, and cost metrics
        """
        from src.utils.calculator import EnergyCalculator
        
        if device_name not in self.hardware_specs:
            return {"error": f"Unknown device: {device_name}"}
        
        specs = self.hardware_specs[device_name]
        duration_hours = duration_minutes / 60
        
        energy_kwh = EnergyCalculator.calculate_power_consumption(
            specs['power_idle_w'],
            specs['power_load_w'],
            utilization_percent,
            duration_hours
        )
        
        co2_total, co2_grid, co2_renewable = EnergyCalculator.calculate_carbon_footprint(
            energy_kwh,
            renewable_percentage=20
        )
        
        cost = EnergyCalculator.calculate_cost(energy_kwh, 0.12)
        
        return {
            "device": device_name,
            "energy_kwh": energy_kwh,
            "co2_kg": co2_total,
            "cost_usd": cost,
            "duration_minutes": duration_minutes,
            "utilization_percent": utilization_percent,
            "power_specs": {
                "idle_w": specs['power_idle_w'],
                "load_w": specs['power_load_w'],
                "efficiency_tflops_per_w": specs.get('energy_efficiency_ratio', 0)
            }
        }
    
    def optimize_workload(
        self,
        task_description: str,
        optimize_for: str = "balanced",
        duration_minutes: int = 60
    ) -> Dict:
        """
        Complete optimization pipeline:
        1. Analyze workload
        2. Recommend hardware
        3. Simulate execution
        4. Return optimization results
        """
        # Step 1: Analyze
        analysis = self.analyze_workload(task_description)
        
        # Step 2: Recommend
        device, recommendation = self.recommend_hardware(analysis, optimize_for)
        
        # Step 3: Simulate
        simulation = self.simulate_execution(device, duration_minutes)
        
        # Combine results
        result = {
            "task_id": self._generate_task_id(),
            "task_description": task_description,
            "analysis": analysis,
            "recommendation": recommendation,
            "device": device,
            "execution_simulation": simulation,
            "optimization_summary": {
                "device_selected": device,
                "estimated_energy_savings": "45-80%",
                "estimated_cost_savings": "30-70%",
                "carbon_reduction": "40-85%"
            }
        }
        
        # Store in history
        self.execution_history.append(result)
        
        return result
    
    def _generate_task_id(self) -> str:
        """Generate unique task ID"""
        return f"TASK-{len(self.execution_history) + 1:05d}"
    
    def get_summary_stats(self) -> Dict:
        """Get aggregated statistics from execution history"""
        from src.utils.calculator import MetricsAggregator
        
        return MetricsAggregator.calculate_summary_stats(
            [h.get('execution_simulation', {}) for h in self.execution_history]
        )
