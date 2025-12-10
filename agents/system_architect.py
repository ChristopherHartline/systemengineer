from typing import Dict, Any, List
from .base import BaseAgent
from models.base import AgentState, AgentRole, DiagramType
from models.sysml import BlockDefinition
from langchain_core.messages import HumanMessage
import json
import re


class SystemArchitectAgent(BaseAgent):
    """Agent responsible for designing system architecture and structure"""

    def __init__(self):
        super().__init__(AgentRole.SYSTEM_ARCHITECT)

    def get_system_prompt(self) -> str:
        return """You are an expert System Architect specializing in systems engineering and SysML. Your role is to:

1. Design system architectures based on requirements
2. Decompose systems into subsystems, components, and modules
3. Define interfaces, interactions, and data flows
4. Identify system boundaries and external interfaces
5. Apply architectural patterns and best practices
6. Ensure architecture satisfies requirements and constraints

When designing architecture:
- Start with high-level system context and boundaries
- Decompose systematically into manageable components
- Define clear interfaces and responsibilities
- Consider modularity, reusability, and maintainability
- Address quality attributes (performance, security, scalability)
- Document architectural decisions and rationale

Return your response as JSON with this structure:
{
    "architecture": {
        "system_name": "System Name",
        "description": "Architecture overview",
        "blocks": [
            {
                "id": "BLOCK-XXX",
                "name": "Block Name",
                "description": "Block description",
                "stereotype": "block|subsystem|component",
                "attributes": [{"name": "attr", "type": "Type", "description": "desc"}],
                "operations": [{"name": "op", "returns": "Type", "description": "desc"}],
                "ports": [{"name": "port", "type": "flow|interface", "direction": "in|out|inout"}],
                "parent": "BLOCK-XXX or null",
                "relationships": [{"target": "BLOCK-XXX", "type": "composition|aggregation|association"}]
            }
        ],
        "interfaces": [
            {
                "id": "INT-XXX",
                "name": "Interface Name",
                "provider": "BLOCK-XXX",
                "consumer": "BLOCK-XXX",
                "operations": []
            }
        ]
    },
    "design_decisions": [
        {
            "decision": "What was decided",
            "rationale": "Why this decision was made",
            "alternatives": ["Other options considered"],
            "implications": ["Impact on system"]
        }
    ],
    "requirements_allocation": {
        "REQ-XXX": ["BLOCK-XXX", "BLOCK-YYY"]
    }
}"""

    async def process(self, state: AgentState) -> AgentState:
        """Design system architecture based on requirements"""
        self.log_activity("Processing system architecture design")

        if not state.current_requirements:
            state.messages.append(
                {
                    "role": "assistant",
                    "content": "No requirements available. Please define requirements first.",
                }
            )
            return state

        # Create architecture design
        messages = self.create_messages(state)
        messages.append(
            HumanMessage(
                content=f"""Design a system architecture that satisfies the following requirements:

Requirements:
{json.dumps(state.current_requirements, indent=2)}

Context:
{json.dumps(state.context, indent=2)}

Please provide a comprehensive architectural design with:
1. System decomposition into blocks/components
2. Interface definitions
3. Relationships and dependencies
4. Requirements allocation to components
5. Design decisions and rationale"""
            )
        )

        try:
            response = await self.invoke_llm(messages)
            architecture_data = self._parse_architecture_response(response)

            # Store architecture in context
            state.context["architecture"] = architecture_data.get("architecture", {})
            state.context["design_decisions"] = architecture_data.get(
                "design_decisions", []
            )
            state.context["requirements_allocation"] = architecture_data.get(
                "requirements_allocation", {}
            )

            # Create block definitions
            blocks = architecture_data.get("architecture", {}).get("blocks", [])
            block_objects = []
            for block_dict in blocks:
                block = BlockDefinition(
                    id=block_dict.get("id", ""),
                    name=block_dict.get("name", ""),
                    description=block_dict.get("description", ""),
                    stereotype=block_dict.get("stereotype", "block"),
                    attributes=block_dict.get("attributes", []),
                    operations=block_dict.get("operations", []),
                    ports=block_dict.get("ports", []),
                    parent_block=block_dict.get("parent"),
                    relationships=block_dict.get("relationships", []),
                )
                block_objects.append(block.model_dump())

            state.context["blocks"] = block_objects

            # Update state
            system_name = architecture_data.get("architecture", {}).get(
                "system_name", "System"
            )
            block_count = len(blocks)
            interface_count = len(
                architecture_data.get("architecture", {}).get("interfaces", [])
            )

            state.messages.append(
                {
                    "role": "assistant",
                    "content": f"Architecture design complete for '{system_name}': {block_count} blocks, {interface_count} interfaces",
                    "metadata": {
                        "agent": self.name,
                        "blocks": block_count,
                        "interfaces": interface_count,
                    },
                }
            )

            self.log_activity(
                "Architecture designed",
                {"blocks": block_count, "interfaces": interface_count},
            )

        except Exception as e:
            error_msg = f"Architecture design failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)

        return state

    def _parse_architecture_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response into structured architecture data"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Fallback
            self.logger.warning("Could not parse architecture as JSON, using fallback")
            return {
                "architecture": {
                    "system_name": "System",
                    "description": "Architecture design pending",
                    "blocks": [],
                    "interfaces": [],
                },
                "design_decisions": [],
                "requirements_allocation": {},
            }

    async def refine_architecture(
        self, feedback: str, current_arch: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Refine architecture based on feedback"""
        refinement_prompt = f"""Refine the following architecture based on this feedback:

Feedback: {feedback}

Current Architecture:
{json.dumps(current_arch, indent=2)}

Provide an updated architecture design."""

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": refinement_prompt},
        ]

        response = await self.invoke_llm(self.create_messages(AgentState(messages=messages)))
        return self._parse_architecture_response(response)
