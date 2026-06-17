"""
Deterministic Workload Strategist: use heuristics to assign workloads to devices and times.
"""
from typing import Dict, List, Any, Tuple
from src.core.resource_manager import ResourceManager
import random


class Strategist:
    def __init__(self, engine, resource_manager: ResourceManager):
        self.engine = engine
        self.rm = resource_manager

    def score_assignment(self, workload: Dict[str, Any], device: str, start_hour: int) -> float:
        # Heuristic: prefer recommended device, lower carbon, and earlier start
        rec = workload.get("recommended_device")
        score = 0.0
        if rec == device:
            score += 10.0
        # penalize later starts
        score -= start_hour * 0.1
        # small random tie-breaker
        score += random.random() * 0.01
        return score

    def plan(self, workloads: List[Dict[str, Any]], start_window: Tuple[int, int] = (0, 23)) -> List[Dict[str, Any]]:
        """
        Create a plan: for each workload, pick device+start within start_window.
        Returns list of allocations {task_id, device, start_hour, duration_hours, reservation_id}
        """
        allocations = []
        devices = list(self.rm.hardware.keys())
        for w in workloads:
            best = None
            best_score = -1e9
            duration = int(max(1, round(w.get("duration_hours", 1))))
            for device in devices:
                # try each hour in window
                for h in range(start_window[0], start_window[1] + 1):
                    if not self.rm.check_availability(device, h, duration):
                        continue
                    s = self.score_assignment(w, device, h)
                    if s > best_score:
                        best_score = s
                        best = (device, h)
            if best is None:
                allocations.append({
                    "task_id": w.get("task_id"),
                    "device": None,
                    "start_hour": None,
                    "duration_hours": duration,
                    "reservation_id": None,
                    "status": "failed"
                })
            else:
                device, h = best
                rid = self.rm.reserve(w.get("task_id"), device, h, duration)
                allocations.append({
                    "task_id": w.get("task_id"),
                    "device": device,
                    "start_hour": h,
                    "duration_hours": duration,
                    "reservation_id": rid,
                    "status": "reserved" if rid else "failed"
                })
        return allocations
