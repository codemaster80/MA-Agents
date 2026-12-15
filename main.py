import asyncio
import json
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import RunUsage, UsageLimits
from agents import load_skill_instructions, MODEL_NAME
from agents import skill_event_storming, skill_core_domain, skill_domain_mappings, skill_bcc
from schemas import EventStormingOutput, CoreDomainChartOutput, DomainMappingsOutput, BoundedContextCanvasOutput

USAGE_LIMITS = UsageLimits(request_limit=20)

load_dotenv()

# Pipeline
async def run_pipeline(run_id: int) -> dict:
    print(f"Starte Run {run_id}...")
    usage = RunUsage()
    fachtext = load_skill_instructions("skills/fachtext.txt")

    # Phase 1: Input = Fachtext
    print("1/4 Starte EventStorming...")
    res1 = await skill_event_storming.run(fachtext, usage=usage, usage_limits=USAGE_LIMITS)
    out1: EventStormingOutput = res1.output

    # Phase 2: Input = nur Output aus Phase 1
    print("2/4 Starte CoreDomainChart...")
    res2 = await skill_core_domain.run(
        out1.model_dump_json(indent=2), usage=usage, usage_limits=USAGE_LIMITS
    )
    out2: CoreDomainChartOutput = res2.output

    # Phase 3: Input = Output aus Phase 1 + Phase 2
    print("3/4 Starte DomainMappings...")
    input_phase3 = json.dumps({
        "event_storming": out1.model_dump(),
        "core_domain_charts": out2.model_dump(),
    }, ensure_ascii=False, indent=2)
    res3 = await skill_domain_mappings.run(input_phase3, usage=usage, usage_limits=USAGE_LIMITS)
    out3: DomainMappingsOutput = res3.output

    # Phase 4: Input = Output aus Phase 1 + Phase 2 + Phase 3
    print("4/4 Starte BoundedContextCanvas...")
    input_phase4 = json.dumps({
        "event_storming": out1.model_dump(),
        "core_domain_charts": out2.model_dump(),
        "domain_mappings": out3.model_dump(),
    }, ensure_ascii=False, indent=2)
    res4 = await skill_bcc.run(input_phase4, usage=usage, usage_limits=USAGE_LIMITS)
    out4: BoundedContextCanvasOutput = res4.output

    # Gesamtergebnis speichern
    print("Speichere Ergebnisse...")
    run_artifact = {
        "run_id": run_id,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL_NAME,
        "usage": {
            "requests": usage.requests,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
        },
        "phase1_event_storming": out1.model_dump(),
        "phase2_core_domain_charts": out2.model_dump(),
        "phase3_domain_mappings": out3.model_dump(),
        "phase4_bounded_context_canvas": out4.model_dump(),
    }

    Path("results").mkdir(exist_ok=True)
    out_path = Path(f"results/run_{run_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    out_path.write_text(json.dumps(run_artifact, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Run {run_id} erfolgreich gespeichert unter: {out_path}")
    return run_artifact


async def main():
    for run_id in range(1, 2): # Durchläufe einstellen
        await run_pipeline(run_id)


if __name__ == "__main__":
    asyncio.run(main())