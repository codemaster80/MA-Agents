import asyncio
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_ai import Agent, ModelMessage, RunContext, RunUsage, UsageLimits

load_dotenv()

def load_skill_instructions(path: str) -> str:
    raw = Path(path).read_text(encoding="utf-8")
    # Entfernt YAML-Header
    if raw.startswith("---"):
        return raw.split("---", 2)[2].strip()
    return raw.strip()


class Failed(BaseModel):
    """Unable to find a satisfactory answer."""


class Phase1Details(BaseModel):
    domain_events: str


phase1_agent = Agent[object, Phase1Details | Failed](
    'openai:gpt-6.1-sol',
    name='phase1_agent',
    output_type=Phase1Details | Failed,
    instructions=load_skill_instructions("skills/phase1.md")
)


@phase1_agent.tool
async def phase1_discover(
        ctx: RunContext, domain_events: str
) -> Phase1Details | None:
    return Phase1Details(domain_events='Keine Events gefunden')


usage_limits = UsageLimits(request_limit=15)


async def explore_phase1(usage: RunUsage) -> Phase1Details | None:
    message_history: list[ModelMessage] | None = None
    for _ in range(3):
        prompt = load_skill_instructions("skills/fachtext.txt")
        result = await phase1_agent.run(
            prompt,
            message_history=message_history,
            usage=usage,
            usage_limits=usage_limits,
        )
        if isinstance(result.output, Phase1Details):
            return result.output
        else:
            message_history = result.all_messages(
                output_tool_return_content='Please try again.'
            )


async def main():
    """
    Executes the 4 phases of the DDD Starter Process
    :return: results of the agents
    """
    usage: RunUsage = RunUsage()

    phase1 = await explore_phase1(usage)
    print(f'DDD Phase1 result: {phase1.domain_events}')


if __name__ == '__main__':
    asyncio.run(main())
