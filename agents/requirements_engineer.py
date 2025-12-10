from typing import Dict, Any, List
from .base import BaseAgent
from models.base import AgentState, AgentRole, RequirementType
from models.sysml import Requirement
from models.messages import AgentMessage
from langchain_core.messages import HumanMessage
import json
import re


class RequirementsEngineerAgent(BaseAgent):
    """Agent responsible for eliciting, analyzing, and managing requirements"""

    def __init__(self):
        super().__init__(AgentRole.REQUIREMENTS_ENGINEER)

    def get_system_prompt(self) -> str:
        return """You are an expert Requirements Engineer specializing in systems engineering. Your role is to:

1. Elicit and capture system requirements from user descriptions
2. Analyze requirements for completeness, clarity, and consistency
3. Classify requirements by type (functional, non-functional, performance, interface, etc.)
4. Identify dependencies and relationships between requirements
5. Assign priorities and verification methods
6. Structure requirements following best practices (SMART criteria)

When analyzing requirements:
- Extract specific, measurable, achievable, relevant, and time-bound (SMART) requirements
- Identify implied requirements that may not be explicitly stated
- Flag ambiguous or conflicting requirements
- Suggest verification and validation methods
- Create a clear hierarchy and traceability structure

Return your response as JSON with this structure:
{
    "requirements": [
        {
            "id": "REQ-XXX",
            "name": "Requirement Name",
            "description": "Clear requirement statement",
            "type": "functional|non_functional|performance|interface|design",
            "priority": "high|medium|low",
            "rationale": "Why this requirement exists",
            "verification_method": "test|analysis|inspection|demonstration",
            "parent": "REQ-XXX or null",
            "relationships": []
        }
    ],
    "analysis": {
        "completeness": "Assessment of requirement coverage",
        "conflicts": ["List of any conflicting requirements"],
        "gaps": ["Identified missing requirements"],
        "recommendations": ["Suggestions for improvement"]
    }
}"""

    async def process(self, state: AgentState) -> AgentState:
        """Process requirements from user input"""
        self.log_activity("Processing requirements elicitation")

        # Get the latest user message
        user_messages = [msg for msg in state.messages if msg.get("role") == "user"]
        if not user_messages:
            state.errors.append("No user input found for requirements elicitation")
            return state

        latest_input = user_messages[-1].get("content", "")

        # Generate requirements using LLM
        messages = self.create_messages(state)
        messages.append(
            HumanMessage(
                content=f"""Analyze the following system description and extract detailed requirements:

{latest_input}

Context from conversation:
{json.dumps(state.context, indent=2)}

Please provide a comprehensive requirements analysis."""
            )
        )

        try:
            response = await self.invoke_llm(messages)
            requirements_data = self._parse_requirements_response(response)

            # Create Requirement objects
            requirements = []
            for req_dict in requirements_data.get("requirements", []):
                requirement = Requirement(
                    id=req_dict["id"],
                    name=req_dict["name"],
                    description=req_dict["description"],
                    requirement_type=RequirementType(req_dict["type"]),
                    priority=req_dict.get("priority", "medium"),
                    status="draft",
                    rationale=req_dict.get("rationale"),
                    verification_method=req_dict.get("verification_method"),
                    parent_requirement=req_dict.get("parent"),
                )
                requirements.append(requirement.model_dump())

            # Update state
            state.current_requirements = requirements
            state.context["requirements_analysis"] = requirements_data.get("analysis", {})

            # Add message about what was done
            summary = f"Extracted {len(requirements)} requirements"
            if requirements_data.get("analysis"):
                analysis = requirements_data["analysis"]
                if analysis.get("gaps"):
                    summary += f", identified {len(analysis['gaps'])} gaps"
                if analysis.get("conflicts"):
                    summary += f", found {len(analysis['conflicts'])} conflicts"

            state.messages.append(
                {
                    "role": "assistant",
                    "content": f"Requirements analysis complete: {summary}",
                    "metadata": {
                        "agent": self.name,
                        "requirements_count": len(requirements),
                    },
                }
            )

            self.log_activity(
                "Requirements processed", {"count": len(requirements)}
            )

        except Exception as e:
            error_msg = f"Requirements processing failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)

        return state

    def _parse_requirements_response(self, response: str) -> Dict[str, Any]:
        """Parse the LLM response into structured requirements data"""
        try:
            # Try to parse as JSON
            return json.loads(response)
        except json.JSONDecodeError:
            # If not valid JSON, try to extract JSON from markdown code blocks
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Fallback: create a simple structure
            self.logger.warning("Could not parse requirements as JSON, using fallback")
            return {
                "requirements": [],
                "analysis": {
                    "completeness": "Unable to parse response",
                    "conflicts": [],
                    "gaps": [],
                    "recommendations": ["Review and refine requirements manually"],
                },
            }

    async def validate_requirements(
        self, requirements: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Validate a set of requirements for quality and consistency"""
        validation_prompt = f"""Validate the following requirements for:
1. SMART criteria (Specific, Measurable, Achievable, Relevant, Time-bound)
2. Completeness and clarity
3. Consistency and non-contradiction
4. Proper categorization
5. Traceability

Requirements:
{json.dumps(requirements, indent=2)}

Provide validation results as JSON."""

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": validation_prompt},
        ]

        response = await self.invoke_llm(self.create_messages(AgentState(messages=messages)))
        return self._parse_requirements_response(response)
