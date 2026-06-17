"""
Simple Resource Manager for demo: device models, reservations, and availability checks.
"""
from typing import Dict, List, Optional
from datetime import datetime


class Reservation:
    def __init__(self, reservation_id: str, task_id: str, device: str, start_hour: int, duration_hours: int):
        self.reservation_id = reservation_id
        self.task_id = task_id
        self.device = device
        self.start_hour = start_hour
        self.duration_hours = duration_hours

    def overlaps(self, other_start: int, other_duration: int) -> bool:
        # Simple overlap on 24-hour modular timeline
        my_hours = {(self.start_hour + i) % 24 for i in range(self.duration_hours)}
        other_hours = {(other_start + i) % 24 for i in range(other_duration)}
        return len(my_hours & other_hours) > 0


class ResourceManager:
    def __init__(self, hardware_specs: Dict[str, Dict]):
        self.hardware = hardware_specs
        # reservations per device
        self.reservations: Dict[str, List[Reservation]] = {d: [] for d in hardware_specs.keys()}
        self._next_res_id = 1

    def check_availability(self, device: str, start_hour: int, duration_hours: int) -> bool:
        # For demo, assume each device can run one task at a time
        for r in self.reservations.get(device, []):
            if r.overlaps(start_hour, duration_hours):
                return False
        return True

    def reserve(self, task_id: str, device: str, start_hour: int, duration_hours: int) -> Optional[str]:
        if not self.check_availability(device, start_hour, duration_hours):
            return None
        rid = f"R-{self._next_res_id:05d}"
        self._next_res_id += 1
        r = Reservation(rid, task_id, device, start_hour, duration_hours)
        self.reservations[device].append(r)
        return rid

    def release(self, reservation_id: str) -> bool:
        for device, lst in self.reservations.items():
            for r in lst:
                if r.reservation_id == reservation_id:
                    lst.remove(r)
                    return True
        return False

    def snapshot(self) -> Dict[str, int]:
        # Return number of reservations per device
        return {d: len(lst) for d, lst in self.reservations.items()}
