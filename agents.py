# Predefined Skills
from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import Agent
from schemas import EventStormingOutput, CoreDomainChartOutput, DomainMappingsOutput, BoundedContextCanvasOutput
MODEL_NAME = "openai:gpt-6.1-sol"
load_dotenv()

def load_skill_instructions(path: str) -> str:
    raw = Path(path).read_text(encoding="utf-8")
    if raw.startswith("---"):
        return raw.split("---", 2)[2].strip()
    return raw.strip()

skill_event_storming = Agent(
    MODEL_NAME,
    name="skill_1_event_storming",
    output_type=EventStormingOutput,
    instructions=load_skill_instructions("skills/phase1.md"),
)

skill_core_domain = Agent(
    MODEL_NAME,
    name="skill_2_core_domain_charts",
    output_type=CoreDomainChartOutput,
    instructions=load_skill_instructions("skills/phase2.md"),
)

skill_domain_mappings = Agent(
    MODEL_NAME,
    name="skill_3_domain_mappings",
    output_type=DomainMappingsOutput,
    instructions=load_skill_instructions("skills/phase3.md"),
)

skill_bcc = Agent(
    MODEL_NAME,
    name="skill_4_bounded_context_canvas",
    output_type=BoundedContextCanvasOutput,
    instructions=load_skill_instructions("skills/phase4.md"),
)