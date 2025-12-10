from typing import Dict, Any, Optional, List
from .base import BaseAgent
from models.base import AgentState, AgentRole
from langchain_core.messages import HumanMessage
import json
import re


class OrchestratorAgent(BaseAgent):
    """Agent responsible for orchestrating the workflow and coordinating other agents"""

    def __init__(self):
        super().__init__(AgentRole.ORCHESTRATOR)

    def get_system_prompt(self) -> str:
        return """You are the Orchestrator agent responsible for coordinating the system engineering workflow. Your role is to:

1. Analyze user requests and determine appropriate workflow
2. Route tasks to the correct specialized agents
3. Determine the sequence of agent execution
4. Monitor workflow progress and handle errors
5. Synthesize results from multiple agents
6. Provide user-friendly summaries and responses

Available agents:
- REQUIREMENTS_ENGINEER: Elicits and analyzes requirements
- SYSTEM_ARCHITECT: Designs system architecture
- DIAGRAM_GENERATOR: Creates SysML/PlantUML diagrams and DoDAF operational views
- VLM_INTERPRETER: Analyzes diagram images using vision
- VALIDATOR: Validates requirements, architecture, and diagrams

## DoDAF Knowledge:
The system supports DoDAF (Department of Defense Architecture Framework) 2.0 views:
- **OV-1 (High-Level Operational Concept)**: Mission scope, operational context, high-level graphic
- **OV-2 (Operational Resource Flow)**: Operational nodes and resource exchanges
- **OV-4 (Organizational Relationships)**: Command structures and organizational connections
- **OV-5 (Operational Activity Model)**: Activities, data flows, business process
- **SV-1 (Systems Interface Description)**: System nodes and interfaces
- **SV-2 (Systems Resource Flow Description)**: Resource flows between systems

When a user requests a DoDAF view (e.g., "Create an OV-1 for..."), recognize this as a diagram generation request.

Common workflows:
1. New System Design: Requirements Engineer → System Architect → Diagram Generator → Validator
2. DoDAF View Request: Requirements Engineer → System Architect → Diagram Generator
3. Diagram Analysis: VLM Interpreter → Requirements Engineer → Validator
4. Requirements Update: Requirements Engineer → Validator → System Architect
5. Architecture Refinement: System Architect → Diagram Generator → VLM Interpreter → Validator

When orchestrating:
- Determine the user's intent and desired outcome
- Recognize DoDAF view requests (OV-1, SV-1, etc.) as diagram generation tasks
- Select the appropriate workflow sequence
- Consider the current state and available artifacts
- Handle dependencies between agents
- Provide clear progress updates
- Summarize results in user-friendly language

Return your decision as JSON with this structure:
{
    "intent": "User's intent description",
    "workflow": ["AGENT_1", "AGENT_2", "AGENT_3"],
    "reasoning": "Why this workflow was chosen",
    "next_agent": "AGENT_NAME",
    "user_message": "Message to display to user"
}"""

    async def process(self, state: AgentState) -> AgentState:
        """Determine the next agent to execute"""
        self.log_activity("Orchestrating workflow")

        try:
            # Analyze current state and determine next steps
            decision = await self._determine_next_action(state)

            # Update state with orchestration decision
            state.context["orchestration"] = {
                "intent": decision.get("intent"),
                "workflow": decision.get("workflow", []),
                "reasoning": decision.get("reasoning"),
            }

            # Set next agent
            next_agent_name = decision.get("next_agent")
            if next_agent_name:
                try:
                    state.current_agent = AgentRole(next_agent_name.lower())
                except ValueError:
                    self.logger.warning(f"Invalid agent role: {next_agent_name}")
                    state.current_agent = None

            # Add user message if provided
            user_message = decision.get("user_message")
            if user_message:
                state.messages.append(
                    {
                        "role": "assistant",
                        "content": user_message,
                        "metadata": {"agent": self.name},
                    }
                )

            self.log_activity(
                "Workflow determined",
                {"next_agent": next_agent_name, "intent": decision.get("intent")},
            )

        except Exception as e:
            error_msg = f"Orchestration failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)

        return state

    async def _determine_next_action(self, state: AgentState) -> Dict[str, Any]:
        """Determine the next action based on state"""
        # Get user's latest message
        user_messages = [msg for msg in state.messages if msg.get("role") == "user"]
        latest_input = user_messages[-1].get("content", "") if user_messages else ""

        # Create context summary
        context_summary = {
            "has_requirements": len(state.current_requirements) > 0,
            "has_architecture": "architecture" in state.context,
            "has_diagrams": len(state.diagrams) > 0,
            "has_analysis": len(state.analysis_results) > 0,
            "has_validation": len(state.validation_results) > 0,
            "error_count": len(state.errors),
        }

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {
                "role": "user",
                "content": f"""Determine the next action for this workflow:

User Request: {latest_input}

Current State:
{json.dumps(context_summary, indent=2)}

Recent Messages:
{json.dumps(state.messages[-5:], indent=2)}

What should happen next? Which agent should execute?""",
            },
        ]

        response = await self.invoke_llm(
            self.create_messages(AgentState(messages=messages))
        )
        return self._parse_orchestration_response(response, state)

    def _parse_orchestration_response(
        self, response: str, state: AgentState
    ) -> Dict[str, Any]:
        """Parse orchestration decision from LLM"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Fallback: use heuristics
            return self._heuristic_orchestration(state)

    def _heuristic_orchestration(self, state: AgentState) -> Dict[str, Any]:
        """Fallback heuristic-based orchestration"""
        # Simple rule-based decision
        if not state.current_requirements:
            return {
                "intent": "Elicit requirements",
                "workflow": ["requirements_engineer"],
                "reasoning": "No requirements found, starting with requirements elicitation",
                "next_agent": "requirements_engineer",
                "user_message": "Let me start by analyzing your requirements...",
            }
        elif not state.context.get("architecture"):
            return {
                "intent": "Design architecture",
                "workflow": ["system_architect", "diagram_generator"],
                "reasoning": "Requirements exist, proceeding to architecture design",
                "next_agent": "system_architect",
                "user_message": "Now I'll design the system architecture based on the requirements...",
            }
        elif not state.diagrams:
            return {
                "intent": "Generate diagrams",
                "workflow": ["diagram_generator"],
                "reasoning": "Architecture exists, generating diagrams",
                "next_agent": "diagram_generator",
                "user_message": "Creating visual diagrams of the architecture...",
            }
        elif not state.validation_results:
            return {
                "intent": "Validate design",
                "workflow": ["validator"],
                "reasoning": "Design complete, performing validation",
                "next_agent": "validator",
                "user_message": "Validating the design against requirements...",
            }
        else:
            return {
                "intent": "Complete",
                "workflow": [],
                "reasoning": "All workflow steps completed",
                "next_agent": None,
                "user_message": "System engineering workflow complete! What would you like to do next?",
            }

    def create_workflow_summary(self, state: AgentState) -> str:
        """Create a summary of the workflow execution"""
        summary_parts = []

        if state.current_requirements:
            summary_parts.append(
                f"✓ Requirements: {len(state.current_requirements)} defined"
            )

        if state.context.get("blocks"):
            summary_parts.append(
                f"✓ Architecture: {len(state.context['blocks'])} blocks designed"
            )

        if state.diagrams:
            summary_parts.append(f"✓ Diagrams: {len(state.diagrams)} generated")

        if state.analysis_results:
            summary_parts.append(
                f"✓ Analysis: {len(state.analysis_results)} completed"
            )

        if state.validation_results:
            latest_validation = state.validation_results[-1]
            status = latest_validation.get("validation_summary", {}).get(
                "overall_status", "unknown"
            )
            score = latest_validation.get("validation_summary", {}).get("score", 0)
            summary_parts.append(f"✓ Validation: {status} (score: {score}/100)")

        if state.errors:
            summary_parts.append(f"⚠ Errors: {len(state.errors)}")

        return "\n".join(summary_parts)
