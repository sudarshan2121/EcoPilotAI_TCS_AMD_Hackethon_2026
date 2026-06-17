"""
Advanced AI Agents using CrewAI for workload analysis and optimization
"""
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI
from typing import Dict, Tuple


class WorkloadAnalysisAgents:
    """Crew of AI agents for comprehensive workload analysis"""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        """Initialize agents with specified LLM"""
        self.llm = ChatOpenAI(model=model, temperature=0.3)
        self.agents = self._create_agents()
    
    def _create_agents(self) -> Dict:
        """Create specialized agents"""
        
        # Agent 1: Workload Classifier
        classifier = Agent(
            role='Workload Classification Expert',
            goal='Accurately classify AI workloads by intensity, complexity, and resource requirements',
            backstory="""You are an expert in AI workload characterization with deep knowledge of:
            - LLM training and inference workloads
            - Data processing pipelines
            - Edge computing scenarios
            - Real-time inference systems
            
            You classify tasks as LIGHT, MEDIUM, or HEAVY based on computational complexity,
            memory requirements, and throughput needs.""",
            llm=self.llm,
            verbose=True
        )
        
        # Agent 2: Hardware Strategist
        strategist = Agent(
            role='AMD Hardware Optimization Strategist',
            goal='Match workloads to optimal AMD hardware for energy efficiency and cost savings',
            backstory="""You are a specialist in AMD hardware architecture with expertise in:
            - AMD Instinct MI300X (high-performance GPU training/inference)
            - AMD EPYC 9754 (general-purpose CPU, data center workloads)
            - AMD Ryzen AI Edge (ultra-low power edge computing)
            
            Your goal is to minimize power consumption, reduce carbon footprint, and cut operational costs
            while maintaining performance requirements.""",
            llm=self.llm,
            verbose=True
        )
        
        # Agent 3: Energy Analyst
        energy_analyst = Agent(
            role='Energy & Sustainability Analyst',
            goal='Calculate environmental impact and recommend carbon-neutral execution strategies',
            backstory="""You have expertise in:
            - Power consumption modeling
            - Carbon footprint calculation
            - Renewable energy integration
            - Sustainability reporting
            
            You provide detailed analysis on how workload choices impact the environment
            and recommend strategies to minimize carbon emissions.""",
            llm=self.llm,
            verbose=True
        )
        
        # Agent 4: Cost Optimizer
        cost_optimizer = Agent(
            role='Cloud Cost Optimization Expert',
            goal='Identify cost optimization opportunities and recommend budget-efficient solutions',
            backstory="""You analyze:
            - Compute costs per device
            - Power consumption economics
            - ROI of hardware choices
            - Cost-benefit tradeoffs
            
            You balance performance with cost to provide financially optimal recommendations.""",
            llm=self.llm,
            verbose=True
        )
        
        return {
            "classifier": classifier,
            "strategist": strategist,
            "energy_analyst": energy_analyst,
            "cost_optimizer": cost_optimizer
        }
    
    def analyze_workload(self, task_description: str) -> Dict:
        """
        Run full crew analysis on a workload
        
        Returns comprehensive analysis from all agents
        """
        agents_list = self.agents
        
        # Task 1: Classification
        classify_task = Task(
            description=f"""Analyze this task: "{task_description}"
            
            Classify it as LIGHT, MEDIUM, or HEAVY based on:
            - Computational complexity
            - Memory requirements
            - Estimated throughput needed (TFLOPS)
            - Duration
            
            Provide:
            1. Clear classification
            2. Reasoning with 3-5 key factors
            3. Estimated resource requirements""",
            agent=agents_list["classifier"],
            expected_output="Classification (LIGHT/MEDIUM/HEAVY) with detailed reasoning and resource estimates"
        )
        
        # Task 2: Hardware Recommendation
        hardware_task = Task(
            description=f"""Based on the classification of "{task_description}":
            
            From these AMD devices:
            - AMD Instinct MI300X: 300W load, 1456 TFLOPS, $15/hr
            - AMD EPYC 9754: 150W load, 82.4 TFLOPS, $8/hr
            - AMD Ryzen AI Edge: 25W load, 3 TFLOPS, $2/hr
            
            Select the best hardware and explain:
            1. Why this device matches the workload
            2. Power efficiency advantages
            3. Cost-performance ratio
            4. Alternative considerations""",
            agent=agents_list["strategist"],
            expected_output="Hardware recommendation with detailed justification"
        )
        
        # Task 3: Energy & Carbon Analysis
        energy_task = Task(
            description=f"""Calculate and analyze the environmental impact for "{task_description}":
            
            Provide:
            1. Estimated energy consumption (kWh)
            2. Carbon footprint (kg CO2)
            3. Comparison to other devices
            4. Sustainability recommendations
            5. Carbon offset opportunities""",
            agent=agents_list["energy_analyst"],
            expected_output="Environmental impact analysis with carbon reduction strategies"
        )
        
        # Task 4: Cost Optimization
        cost_task = Task(
            description=f"""Analyze cost implications for "{task_description}":
            
            Provide:
            1. Total operational cost estimate
            2. Cost breakdown per component
            3. Savings vs alternatives (%)
            4. ROI analysis
            5. Budget optimization tips""",
            agent=agents_list["cost_optimizer"],
            expected_output="Cost analysis with optimization opportunities"
        )
        
        # Create and execute crew
        crew = Crew(
            agents=[
                agents_list["classifier"],
                agents_list["strategist"],
                agents_list["energy_analyst"],
                agents_list["cost_optimizer"]
            ],
            tasks=[classify_task, hardware_task, energy_task, cost_task],
            process=Process.sequential,
            verbose=True
        )
        
        result = crew.kickoff()
        
        return {
            "task_description": task_description,
            "agent_analysis": str(result),
            "timestamp": str(self._get_timestamp())
        }
    
    @staticmethod
    def _get_timestamp() -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
