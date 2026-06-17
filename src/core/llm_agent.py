"""
LLM Agent using Groq when GROQ_API_KEY is available.

Behavior:
 - If GROQ_API_KEY is set and the groq library is installed, call the Groq / OpenAI-compatible API
   with a structured prompt requesting a JSON plan.
 - Parse and validate the JSON plan. For each proposed allocation, attempt to reserve with ResourceManager.
 - If any step fails, fallback to deterministic Strategist.plan().

Security: The agent reads API keys only from environment variables. It never logs or exposes keys.
"""
import os
import json
from typing import List, Dict, Any
from src.core.resource_manager import ResourceManager
from src.core.strategist import Strategist


class LLMAgent:
    def __init__(self, engine, resource_manager: ResourceManager, groq_model: str = "groq/llama3-70b-8192"):
        self.engine = engine
        self.rm = resource_manager
        self.strategist = Strategist(engine, resource_manager)
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.groq_model = groq_model

    def _call_groq(self, prompt: str, max_tokens: int = 1024) -> str:
        """Call groq SDK if available. Return raw text response or raise on failure."""
        try:
            import groq
        except Exception:
            raise RuntimeError("groq SDK not installed")

        client = groq.Groq(api_key=self.api_key)
        resp = client.generate(self.groq_model, prompt, max_tokens=max_tokens)
        # response shape may vary; ensure we return text
        if isinstance(resp, dict) and 'text' in resp:
            return resp['text']
        if hasattr(resp, 'text'):
            return resp.text
        return str(resp)

    def _build_prompt(self, workloads: List[Dict[str, Any]]) -> str:
        """Create a concise prompt asking for a JSON array of allocations.

        Output format (JSON array of objects):
        [
          {"task_id": "T1", "device": "AMD_Instinct_MI300X", "start_hour": 2, "duration_hours": 48}
        ]
        """
        items = []
        for w in workloads:
            items.append({
                "task_id": w.get("task_id"),
                "description": w.get("description"),
                "duration_hours": w.get("duration_hours"),
                "utilization": w.get("utilization"),
                "recommended_device": w.get("recommended_device")
            })
        system = "You are an agent that schedules AI workloads to available devices."
        instruction = (
            "Given the following workloads, propose a JSON array of allocations. "
            "Each allocation must include: task_id, device, start_hour (0-23), duration_hours. "
            "Do not include any other fields. Ensure JSON only in the response.\n\n"
        )
        prompt = system + "\n\n" + instruction + json.dumps(items, indent=2)
        return prompt

    def propose_plan(self, workloads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # If GROQ key and SDK available, attempt remote plan; otherwise use strategist
        if not self.api_key:
            return self.strategist.plan(workloads)

        try:
            prompt = self._build_prompt(workloads)
            raw = self._call_groq(prompt)

            # Attempt to extract JSON from the response
            start = raw.find('[')
            end = raw.rfind(']')
            if start == -1 or end == -1:
                raise ValueError("No JSON array found in LLM response")
            json_text = raw[start:end+1]
            allocations = json.loads(json_text)

            # Validate allocations and try to reserve via ResourceManager
            validated = []
            for a in allocations:
                task_id = a.get('task_id')
                device = a.get('device')
                start_hour = int(a.get('start_hour'))
                duration = int(max(1, round(a.get('duration_hours', 1))))
                if not self.rm.check_availability(device, start_hour, duration):
                    validated.append({
                        'task_id': task_id,
                        'device': device,
                        'start_hour': start_hour,
                        'duration_hours': duration,
                        'reservation_id': None,
                        'status': 'failed'
                    })
                    continue
                rid = self.rm.reserve(task_id, device, start_hour, duration)
                validated.append({
                    'task_id': task_id,
                    'device': device,
                    'start_hour': start_hour,
                    'duration_hours': duration,
                    'reservation_id': rid,
                    'status': 'reserved' if rid else 'failed'
                })

            return validated
        except Exception:
            # On any failure, fallback to deterministic strategist
            return self.strategist.plan(workloads)
