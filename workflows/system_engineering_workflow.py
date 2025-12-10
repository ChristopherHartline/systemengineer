from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
from models.base import AgentState, AgentRole
from agents import (
    OrchestratorAgent,
    RequirementsEngineerAgent,
    SystemArchitectAgent,
    DiagramGeneratorAgent,
    VLMInterpreterAgent,
    ValidatorAgent,
)
import logging

logger = logging.getLogger(__name__)


class SystemEngineeringWorkflow:
    """LangGraph workflow for system engineering process"""

    def __init__(self):
        self.orchestrator = OrchestratorAgent()
        self.requirements_engineer = RequirementsEngineerAgent()
        self.system_architect = SystemArchitectAgent()
        self.diagram_generator = DiagramGeneratorAgent()
        self.vlm_interpreter = VLMInterpreterAgent()
        self.validator = ValidatorAgent()

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        # Create the graph
        workflow = StateGraph(AgentState)

        # Add nodes for each agent
        workflow.add_node("orchestrator", self._orchestrator_node)
        workflow.add_node("requirements_engineer", self._requirements_engineer_node)
        workflow.add_node("system_architect", self._system_architect_node)
        workflow.add_node("diagram_generator", self._diagram_generator_node)
        workflow.add_node("vlm_interpreter", self._vlm_interpreter_node)
        workflow.add_node("validator", self._validator_node)

        # Set entry point
        workflow.set_entry_point("orchestrator")

        # Add conditional edges from orchestrator to other agents
        workflow.add_conditional_edges(
            "orchestrator",
            self._route_after_orchestrator,
            {
                "requirements_engineer": "requirements_engineer",
                "system_architect": "system_architect",
                "diagram_generator": "diagram_generator",
                "vlm_interpreter": "vlm_interpreter",
                "validator": "validator",
                "end": END,
            },
        )

        # All other agents route back to orchestrator or end
        for agent_name in [
            "requirements_engineer",
            "system_architect",
            "diagram_generator",
            "vlm_interpreter",
            "validator",
        ]:
            workflow.add_conditional_edges(
                agent_name,
                self._route_to_next,
                {
                    "orchestrator": "orchestrator",
                    "end": END,
                },
            )

        return workflow.compile()

    async def _orchestrator_node(self, state: AgentState) -> AgentState:
        """Orchestrator node - determines workflow routing"""
        logger.info("Executing orchestrator node")
        try:
            state = await self.orchestrator.process(state)
        except Exception as e:
            logger.error(f"Orchestrator node failed: {e}")
            state.errors.append(f"Orchestrator error: {str(e)}")
        return state

    async def _requirements_engineer_node(self, state: AgentState) -> AgentState:
        """Requirements Engineer node"""
        logger.info("Executing requirements engineer node")
        try:
            state = await self.requirements_engineer.process(state)
        except Exception as e:
            logger.error(f"Requirements engineer node failed: {e}")
            state.errors.append(f"Requirements engineer error: {str(e)}")
        return state

    async def _system_architect_node(self, state: AgentState) -> AgentState:
        """System Architect node"""
        logger.info("Executing system architect node")
        try:
            state = await self.system_architect.process(state)
        except Exception as e:
            logger.error(f"System architect node failed: {e}")
            state.errors.append(f"System architect error: {str(e)}")
        return state

    async def _diagram_generator_node(self, state: AgentState) -> AgentState:
        """Diagram Generator node"""
        logger.info("Executing diagram generator node")
        try:
            state = await self.diagram_generator.process(state)
        except Exception as e:
            logger.error(f"Diagram generator node failed: {e}")
            state.errors.append(f"Diagram generator error: {str(e)}")
        return state

    async def _vlm_interpreter_node(self, state: AgentState) -> AgentState:
        """VLM Interpreter node"""
        logger.info("Executing VLM interpreter node")
        try:
            state = await self.vlm_interpreter.process(state)
        except Exception as e:
            logger.error(f"VLM interpreter node failed: {e}")
            state.errors.append(f"VLM interpreter error: {str(e)}")
        return state

    async def _validator_node(self, state: AgentState) -> AgentState:
        """Validator node"""
        logger.info("Executing validator node")
        try:
            state = await self.validator.process(state)
        except Exception as e:
            logger.error(f"Validator node failed: {e}")
            state.errors.append(f"Validator error: {str(e)}")
        return state

    def _route_after_orchestrator(
        self, state: AgentState
    ) -> Literal[
        "requirements_engineer",
        "system_architect",
        "diagram_generator",
        "vlm_interpreter",
        "validator",
        "end",
    ]:
        """Route to the next agent after orchestrator"""
        if state.current_agent is None:
            logger.info("No next agent specified, ending workflow")
            return "end"

        # Check for critical errors
        if len(state.errors) > 5:
            logger.warning("Too many errors, ending workflow")
            return "end"

        agent_map = {
            AgentRole.REQUIREMENTS_ENGINEER: "requirements_engineer",
            AgentRole.SYSTEM_ARCHITECT: "system_architect",
            AgentRole.DIAGRAM_GENERATOR: "diagram_generator",
            AgentRole.VLM_INTERPRETER: "vlm_interpreter",
            AgentRole.VALIDATOR: "validator",
        }

        next_node = agent_map.get(state.current_agent, "end")
        logger.info(f"Routing to: {next_node}")
        return next_node

    def _route_to_next(self, state: AgentState) -> Literal["orchestrator", "end"]:
        """Determine if workflow should continue or end"""
        # Check if there are critical errors
        if len(state.errors) > 5:
            logger.warning("Too many errors, ending workflow")
            return "end"

        # Check if we're in a simple direct workflow (no orchestration needed)
        if state.context.get("direct_workflow", False):
            return "end"

        # Default: go back to orchestrator for next decision
        return "orchestrator"

    async def run(self, user_input: str, context: Dict[str, Any] = None) -> AgentState:
        """Run the workflow with user input"""
        # Initialize state
        initial_state = AgentState(
            messages=[{"role": "user", "content": user_input}],
            context=context or {},
        )

        logger.info(f"Starting workflow with input: {user_input[:100]}...")

        # Execute the graph
        try:
            final_state = await self.graph.ainvoke(initial_state)
            logger.info("Workflow completed successfully")
            return final_state
        except Exception as e:
            logger.error(f"Workflow execution failed: {e}")
            initial_state.errors.append(f"Workflow error: {str(e)}")
            return initial_state

    async def run_streaming(
        self, user_input: str, context: Dict[str, Any] = None
    ):
        """Run the workflow with streaming updates"""
        initial_state = AgentState(
            messages=[{"role": "user", "content": user_input}],
            context=context or {},
        )

        logger.info(f"Starting streaming workflow with input: {user_input[:100]}...")

        try:
            async for state in self.graph.astream(initial_state):
                yield state
        except Exception as e:
            logger.error(f"Streaming workflow failed: {e}")
            initial_state.errors.append(f"Workflow error: {str(e)}")
            yield initial_state


# Convenience function to create workflow instance
def create_workflow() -> SystemEngineeringWorkflow:
    """Create and return a new workflow instance"""
    return SystemEngineeringWorkflow()
