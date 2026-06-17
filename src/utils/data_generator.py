"""
Data generation and simulation utilities for demo and testing
"""
import random
import json
from datetime import datetime, timedelta
from typing import List, Dict
import math


class WorkloadGenerator:
    """Generate realistic workload profiles for simulation"""
    
    SAMPLE_TASKS = [
        "Train GPT-3 style language model with 175B parameters",
        "Process and analyze customer sentiment from 5M tweets",
        "Run real-time fraud detection on 1M transactions",
        "Fine-tune BERT model on medical documents",
        "Perform batch inference on 10K product images",
        "Calculate analytics on 500GB data warehouse query",
        "Edge inference on IoT sensor streams",
        "Compress and optimize video library",
        "Generate embeddings for semantic search",
        "Train recommendation system model"
    ]
    
    @staticmethod
    def generate_workload(difficulty: str = "random") -> Dict:
        """Generate a random workload profile"""
        if difficulty == "random":
            difficulty = random.choice(["light", "medium", "heavy"])
        
        if difficulty == "light":
            throughput = random.uniform(0.5, 9)
            duration = random.randint(5, 30)
            utilization = random.uniform(20, 50)
        elif difficulty == "medium":
            throughput = random.uniform(10, 99)
            duration = random.randint(30, 120)
            utilization = random.uniform(50, 80)
        else:  # heavy
            throughput = random.uniform(100, 2000)
            duration = random.randint(120, 480)
            utilization = random.uniform(80, 100)
        
        return {
            "task_description": random.choice(WorkloadGenerator.SAMPLE_TASKS),
            "estimated_throughput_tflops": round(throughput, 2),
            "estimated_duration_minutes": duration,
            "utilization_percent": round(utilization, 1),
            "timestamp": datetime.now().isoformat()
        }
    
    @staticmethod
    def generate_hardware_metrics(
        device_name: str,
        num_samples: int = 10
    ) -> List[Dict]:
        """Generate realistic hardware telemetry data"""
        metrics = []
        base_power = {"AMD_Instinct_MI300X": 150, "AMD_EPYC_9754": 75, "AMD_Ryzen_AI_Edge": 12}
        
        for i in range(num_samples):
            power = base_power.get(device_name, 100)
            utilization = random.uniform(20, 95)
            actual_power = power * (utilization / 100)
            
            metrics.append({
                "timestamp": (datetime.now() - timedelta(minutes=num_samples-i)).isoformat(),
                "device": device_name,
                "power_w": round(actual_power, 2),
                "temperature_c": round(40 + (utilization / 100) * 40, 1),
                "utilization_percent": round(utilization, 1),
                "memory_gb": round(random.uniform(10, 100), 1),
                "throughput_tflops": round(random.uniform(20, 200), 2) if device_name == "AMD_Instinct_MI300X" else 0
            })
        
        return metrics
    
    @staticmethod
    def generate_execution_history(num_tasks: int = 20) -> List[Dict]:
        """Generate historical execution data for analytics"""
        from src.utils.calculator import EnergyCalculator, WorkloadClassifier
        
        history = []
        devices = ["AMD_Instinct_MI300X", "AMD_EPYC_9754", "AMD_Ryzen_AI_Edge"]
        device_specs = {
            "AMD_Instinct_MI300X": {"power_idle_w": 50, "power_load_w": 300, "cost_per_kwh": 0.12},
            "AMD_EPYC_9754": {"power_idle_w": 20, "power_load_w": 150, "cost_per_kwh": 0.12},
            "AMD_Ryzen_AI_Edge": {"power_idle_w": 5, "power_load_w": 25, "cost_per_kwh": 0.12}
        }
        
        for i in range(num_tasks):
            task_time = datetime.now() - timedelta(days=num_tasks-i)
            
            workload = WorkloadGenerator.generate_workload()
            workload_class = WorkloadClassifier.classify_by_throughput(
                workload['estimated_throughput_tflops']
            )
            
            device = random.choice(devices)
            specs = device_specs[device]
            duration_hours = workload['estimated_duration_minutes'] / 60
            
            energy = EnergyCalculator.calculate_power_consumption(
                specs['power_idle_w'],
                specs['power_load_w'],
                workload['utilization_percent'],
                duration_hours
            )
            
            co2_total, _, _ = EnergyCalculator.calculate_carbon_footprint(energy)
            cost = EnergyCalculator.calculate_cost(energy)
            
            history.append({
                "task_id": f"TASK-{i+1:05d}",
                "timestamp": task_time.isoformat(),
                "description": workload['task_description'],
                "workload_class": workload_class,
                "device_used": device,
                "duration_minutes": workload['estimated_duration_minutes'],
                "energy_kwh": energy,
                "co2_kg": co2_total,
                "cost_usd": cost,
                "utilization_percent": workload['utilization_percent']
            })
        
        return sorted(history, key=lambda x: x['timestamp'])


class ReportGenerator:
    """Generate various reports and exports"""
    
    @staticmethod
    def generate_html_report(
        summary_stats: Dict,
        recent_tasks: List[Dict],
        predictions: Dict = None
    ) -> str:
        """Generate an attractive HTML report"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>GreenCompute Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; background: #f5f5f5; margin: 20px; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }}
                h1 {{ color: #2c3e50; border-bottom: 3px solid #27ae60; padding-bottom: 10px; }}
                .metric {{ display: inline-block; width: 22%; margin: 1%; padding: 20px; background: #ecf0f1; border-radius: 8px; text-align: center; }}
                .metric-value {{ font-size: 32px; color: #27ae60; font-weight: bold; }}
                .metric-label {{ color: #7f8c8d; margin-top: 10px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #27ae60; color: white; }}
                tr:hover {{ background-color: #f9f9f9; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🌿 GreenCompute AI Orchestrator - Report</h1>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                
                <h2>📊 Summary Metrics</h2>
                <div class="metric">
                    <div class="metric-value">{summary_stats['total_energy_kwh']}</div>
                    <div class="metric-label">Total Energy (kWh)</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{summary_stats['total_co2_kg']}</div>
                    <div class="metric-label">CO₂ Emissions (kg)</div>
                </div>
                <div class="metric">
                    <div class="metric-value">${summary_stats['total_cost_usd']}</div>
                    <div class="metric-label">Total Cost (USD)</div>
                </div>
                <div class="metric">
                    <div class="metric-value">{summary_stats['trees_saved']}</div>
                    <div class="metric-label">Trees Worth of CO₂</div>
                </div>
                
                <h2>📋 Recent Tasks</h2>
                <table>
                    <tr>
                        <th>Task ID</th>
                        <th>Description</th>
                        <th>Device</th>
                        <th>Energy (kWh)</th>
                        <th>CO₂ (kg)</th>
                        <th>Cost (USD)</th>
                    </tr>
        """
        
        for task in recent_tasks[:10]:
            html += f"""
                    <tr>
                        <td>{task.get('task_id', 'N/A')}</td>
                        <td>{task.get('description', '')[:50]}...</td>
                        <td>{task.get('device_used', 'N/A')}</td>
                        <td>{task.get('energy_kwh', 0)}</td>
                        <td>{task.get('co2_kg', 0)}</td>
                        <td>${task.get('cost_usd', 0)}</td>
                    </tr>
            """
        
        html += """
                </table>
            </div>
        </body>
        </html>
        """
        
        return html
    
    @staticmethod
    def export_json(data: Dict, filename: str) -> str:
        """Export data as JSON"""
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        return f"Report exported to {filename}"
