"""
Utility functions for energy calculations, carbon footprint, and cost analysis
"""
import math
from typing import Dict, Tuple


class EnergyCalculator:
    """Calculate energy consumption, carbon footprint, and costs"""
    
    CO2_PER_KWH_GRID = 0.42  # kg CO2/kWh (US grid average)
    CO2_PER_KWH_RENEWABLE = 0.05  # kg CO2/kWh (renewable)
    
    @staticmethod
    def calculate_power_consumption(
        power_idle_w: float,
        power_load_w: float,
        utilization_percent: float,
        duration_hours: float
    ) -> float:
        """
        Calculate total energy consumed (kWh)
        
        Args:
            power_idle_w: Idle power in watts
            power_load_w: Maximum load power in watts
            utilization_percent: Current utilization (0-100)
            duration_hours: Duration in hours
            
        Returns:
            Energy consumed in kWh
        """
        util_ratio = utilization_percent / 100.0
        avg_power_w = power_idle_w + (power_load_w - power_idle_w) * util_ratio
        energy_kwh = (avg_power_w / 1000.0) * duration_hours
        return round(energy_kwh, 4)
    
    @staticmethod
    def calculate_carbon_footprint(
        energy_kwh: float,
        renewable_percentage: float = 0
    ) -> Tuple[float, float]:
        """
        Calculate carbon footprint for given energy consumption
        
        Args:
            energy_kwh: Energy consumed in kWh
            renewable_percentage: Percentage of renewable energy (0-100)
            
        Returns:
            Tuple of (total_co2_kg, grid_co2_kg, renewable_co2_kg)
        """
        renewable_ratio = renewable_percentage / 100.0
        grid_ratio = 1 - renewable_ratio
        
        co2_from_grid = energy_kwh * EnergyCalculator.CO2_PER_KWH_GRID * grid_ratio
        co2_from_renewable = energy_kwh * EnergyCalculator.CO2_PER_KWH_RENEWABLE * renewable_ratio
        total_co2 = co2_from_grid + co2_from_renewable
        
        return round(total_co2, 4), round(co2_from_grid, 4), round(co2_from_renewable, 4)
    
    @staticmethod
    def calculate_cost(
        energy_kwh: float,
        cost_per_kwh: float = 0.12
    ) -> float:
        """Calculate operational cost"""
        return round(energy_kwh * cost_per_kwh, 4)
    
    @staticmethod
    def calculate_efficiency_score(
        throughput_tflops: float,
        power_load_w: float
    ) -> float:
        """
        Calculate energy efficiency score (TFLOPS per Watt)
        Higher is better
        """
        if power_load_w == 0:
            return 0
        return round(throughput_tflops / power_load_w, 4)
    
    @staticmethod
    def compare_hardware(
        hardware_specs: Dict,
        duration_hours: float,
        utilization_percent: float,
        renewable_percentage: float = 0
    ) -> Dict:
        """
        Compare energy consumption across different hardware
        
        Returns dictionary with metrics for each hardware type
        """
        results = {}
        
        for device_name, specs in hardware_specs.items():
            energy = EnergyCalculator.calculate_power_consumption(
                specs['power_idle_w'],
                specs['power_load_w'],
                utilization_percent,
                duration_hours
            )
            
            co2_total, co2_grid, co2_renewable = EnergyCalculator.calculate_carbon_footprint(
                energy, renewable_percentage
            )
            
            cost = EnergyCalculator.calculate_cost(energy, specs.get('cost_per_kwh', 0.12))
            
            results[device_name] = {
                'energy_kwh': energy,
                'co2_total_kg': co2_total,
                'co2_grid_kg': co2_grid,
                'cost_usd': cost,
                'efficiency_tflops_per_w': specs.get('energy_efficiency_ratio', 0)
            }
        
        return results


class WorkloadClassifier:
    """Classify workload intensity based on characteristics"""
    
    @staticmethod
    def classify_by_throughput(throughput_tflops: float) -> str:
        """Classify based on required computational throughput"""
        if throughput_tflops < 10:
            return "LIGHT"
        elif throughput_tflops < 100:
            return "MEDIUM"
        else:
            return "HEAVY"
    
    @staticmethod
    def classify_by_description(description: str) -> str:
        """Classify workload based on text description using keywords"""
        description_lower = description.lower()
        
        light_keywords = ["sentiment", "small", "simple", "lightweight", "edge", "lightweight", "fast"]
        medium_keywords = ["medium", "moderate", "standard", "normal", "inference", "pipeline"]
        heavy_keywords = ["train", "llm", "large", "heavy", "distributed", "scale", "compute-intensive"]
        
        if any(kw in description_lower for kw in heavy_keywords):
            return "HEAVY"
        elif any(kw in description_lower for kw in medium_keywords):
            return "MEDIUM"
        elif any(kw in description_lower for kw in light_keywords):
            return "LIGHT"
        
        # Default: assume medium if no clear indicators
        return "MEDIUM"
    
    @staticmethod
    def recommend_hardware(
        workload_class: str,
        hardware_specs: Dict,
        optimize_for: str = "cost"
    ) -> Tuple[str, Dict]:
        """
        Recommend best hardware for workload class
        
        Args:
            workload_class: "LIGHT", "MEDIUM", or "HEAVY"
            hardware_specs: Dictionary of hardware specifications
            optimize_for: "cost", "carbon", or "balanced"
            
        Returns:
            Tuple of (recommended_device_name, recommendation_rationale)
        """
        recommendations = {
            "LIGHT": {
                "device": "AMD_Ryzen_AI_Edge",
                "reason": "Ultra-low power edge device perfect for lightweight tasks",
                "savings": "95% power reduction vs GPU"
            },
            "MEDIUM": {
                "device": "AMD_EPYC_9754",
                "reason": "Efficient CPU handles medium workloads with excellent cost-performance",
                "savings": "75% power reduction vs GPU"
            },
            "HEAVY": {
                "device": "AMD_Instinct_MI300X",
                "reason": "High-end GPU optimized for complex AI workloads",
                "savings": "Best throughput-to-power ratio for heavy compute"
            }
        }
        
        rec = recommendations.get(workload_class, recommendations["MEDIUM"])
        
        return rec["device"], {
            "recommended_device": rec["device"],
            "workload_class": workload_class,
            "reason": rec["reason"],
            "power_savings": rec["savings"],
            "estimated_energy_reduction": f"50-95% depending on alternative"
        }


class MetricsAggregator:
    """Aggregate and calculate key metrics for reporting"""
    
    @staticmethod
    def calculate_summary_stats(
        executions: list
    ) -> Dict:
        """Calculate summary statistics from execution history"""
        if not executions:
            return {
                "total_tasks": 0,
                "total_energy_kwh": 0,
                "total_co2_kg": 0,
                "total_cost_usd": 0,
                "avg_efficiency": 0
            }
        
        total_energy = sum(e.get('energy_kwh', 0) for e in executions)
        total_co2 = sum(e.get('co2_kg', 0) for e in executions)
        total_cost = sum(e.get('cost_usd', 0) for e in executions)
        
        return {
            "total_tasks": len(executions),
            "total_energy_kwh": round(total_energy, 4),
            "total_co2_kg": round(total_co2, 4),
            "total_cost_usd": round(total_cost, 4),
            "avg_energy_per_task": round(total_energy / len(executions) if executions else 0, 4),
            "avg_co2_per_task": round(total_co2 / len(executions) if executions else 0, 4),
            "trees_saved": round(total_co2 / 20, 1),  # Avg tree absorbs 20kg CO2/year
            "equivalent_miles": round(total_co2 * 4.6, 0)  # 1kg CO2 = ~4.6 miles car driving
        }
