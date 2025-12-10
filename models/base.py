from enum import Enum
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class DiagramType(str, Enum):
    BLOCK_DEFINITION = "block_definition"
    INTERNAL_BLOCK = "internal_block"
    REQUIREMENTS = "requirements"
    ACTIVITY = "activity"
    STATE_MACHINE = "state_machine"
    USE_CASE = "use_case"
    SEQUENCE = "sequence"
    PARAMETRIC = "parametric"


class RequirementType(str, Enum):
    FUNCTIONAL = "functional"
    NON_FUNCTIONAL = "non_functional"
    PERFORMANCE = "performance"
    INTERFACE = "interface"
    DESIGN = "design"
    VERIFICATION = "verification"
    VALIDATION = "validation"


class AgentRole(str, Enum):
    ORCHESTRATOR = "orchestrator"
    REQUIREMENTS_ENGINEER = "requirements_engineer"
    SYSTEM_ARCHITECT = "system_architect"
    DIAGRAM_GENERATOR = "diagram_generator"
    VLM_INTERPRETER = "vlm_interpreter"
    VALIDATOR = "validator"


class AgentState(BaseModel):
    """Shared state for all agents in the workflow"""

    messages: List[Dict[str, Any]] = Field(default_factory=list)
    current_requirements: List[Dict[str, Any]] = Field(default_factory=list)
    diagrams: List[Dict[str, Any]] = Field(default_factory=list)
    analysis_results: List[Dict[str, Any]] = Field(default_factory=list)
    validation_results: List[Dict[str, Any]] = Field(default_factory=list)
    context: Dict[str, Any] = Field(default_factory=dict)
    current_agent: Optional[AgentRole] = None
    workflow_id: str = Field(default_factory=lambda: datetime.now().isoformat())
    errors: List[str] = Field(default_factory=list)

    class Config:
        arbitrary_types_allowed = True