from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from .base import DiagramType, RequirementType


class SysMLElement(BaseModel):
    """Base class for all SysML elements"""

    id: str
    name: str
    description: Optional[str] = None
    stereotype: Optional[str] = None
    properties: Dict[str, Any] = Field(default_factory=dict)
    relationships: List[Dict[str, Any]] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class BlockDefinition(SysMLElement):
    """Block Definition Diagram element"""

    diagram_type: DiagramType = DiagramType.BLOCK_DEFINITION
    attributes: List[Dict[str, str]] = Field(default_factory=list)
    operations: List[Dict[str, str]] = Field(default_factory=list)
    ports: List[Dict[str, Any]] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    parent_block: Optional[str] = None
    child_blocks: List[str] = Field(default_factory=list)


class Requirement(SysMLElement):
    """Requirements diagram element"""

    diagram_type: DiagramType = DiagramType.REQUIREMENTS
    requirement_type: RequirementType
    priority: str = "medium"
    status: str = "draft"
    rationale: Optional[str] = None
    verification_method: Optional[str] = None
    parent_requirement: Optional[str] = None
    child_requirements: List[str] = Field(default_factory=list)
    satisfies: List[str] = Field(default_factory=list)
    verified_by: List[str] = Field(default_factory=list)


class Activity(SysMLElement):
    """Activity diagram element"""

    diagram_type: DiagramType = DiagramType.ACTIVITY
    initial_node: Optional[str] = None
    final_nodes: List[str] = Field(default_factory=list)
    actions: List[Dict[str, Any]] = Field(default_factory=list)
    control_flows: List[Dict[str, str]] = Field(default_factory=list)
    object_flows: List[Dict[str, str]] = Field(default_factory=list)
    partitions: List[Dict[str, Any]] = Field(default_factory=list)
    parameters: List[Dict[str, str]] = Field(default_factory=list)


class StateMachine(SysMLElement):
    """State Machine diagram element"""

    diagram_type: DiagramType = DiagramType.STATE_MACHINE
    initial_state: Optional[str] = None
    final_states: List[str] = Field(default_factory=list)
    states: List[Dict[str, Any]] = Field(default_factory=list)
    transitions: List[Dict[str, Any]] = Field(default_factory=list)
    events: List[Dict[str, str]] = Field(default_factory=list)
    guards: List[Dict[str, str]] = Field(default_factory=list)