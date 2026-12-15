# Pydantic Output-Verträge
from typing import Literal

from pydantic import BaseModel, Field


class CommandEventMapping(BaseModel):
    actor: str
    command: str = Field(description="Im Imperativ, z.B. BestellungAufgeben")
    domain_event: str = Field(description="In Vergangenheitsform, z.B. Bestellung aufgegeben")


class PolicyMapping(BaseModel):
    policy_name: str
    trigger_event: str
    triggered_command: str


class AggregateDefinition(BaseModel):
    name: str
    commands: list[str]
    domain_events: list[str]


class BoundedContextDraft(BaseModel):
    name: str
    business_focus: str
    ubiquitous_language: list[str]
    in_events: list[str]
    in_commands: list[str]
    out_events: list[str]

# Phase 1: EventStorming
class EventStormingOutput(BaseModel):
    unstructured_domain_events: list[str]
    ordered_domain_events: list[str]
    pain_points: list[str]
    pivotal_events: list[str]
    commands: list[CommandEventMapping]
    policies: list[PolicyMapping]
    read_models: list[str]
    external_systems: list[str]
    aggregates: list[AggregateDefinition]
    bounded_contexts: list[BoundedContextDraft]


class SubdomainClassification(BaseModel):
    subdomain_name: str
    subdomain_type: Literal["Core", "Supporting", "Generic"]
    assigned_domain_events: list[str]
    complexity_score: int = Field(ge=1, le=10)
    differentiation_score: int = Field(ge=1, le=10)
    strategy: str

# Phase 2: Core Domain Charts
class CoreDomainChartOutput(BaseModel):
    subdomains: list[SubdomainClassification]


class DomainMappingItem(BaseModel):
    upstream_context: str
    downstream_context: str
    integration_pattern: str
    trigger_event: str
    business_meaning: str

# Phase 3: Domain Mappings
class DomainMappingsOutput(BaseModel):
    mappings: list[DomainMappingItem]


class BoundedContextCanvasItem(BaseModel):
    context_name: str
    subdomain_type: Literal["Core", "Supporting", "Generic"]
    strategy_type: str
    business_focus: str
    ubiquitous_language: list[str]
    assigned_events_commands: dict[str, list[str]]
    business_rules_invariants: list[str]

# Phase 4: Bounded Context Canvas
class BoundedContextCanvasOutput(BaseModel):
    canvases: list[BoundedContextCanvasItem]