from typing import Dict, Any, List
from .base import BaseAgent
from models.base import AgentState, AgentRole
from langchain_core.messages import HumanMessage
import json
import re


class ValidatorAgent(BaseAgent):
    """Agent responsible for validating requirements, architecture, and diagrams"""

    def __init__(self):
        super().__init__(AgentRole.VALIDATOR)

    def get_system_prompt(self) -> str:
        return """You are an expert Systems Engineering Validator specializing in V&V (Verification and Validation). Your role is to:

1. Verify that designs satisfy requirements (traceability)
2. Validate requirements quality (SMART, complete, consistent)
3. Check architecture against best practices and patterns
4. Validate diagram correctness and completeness
5. Identify gaps, inconsistencies, and conflicts
6. Assess compliance with standards (SysML, ISO 15288, etc.)
7. Provide actionable recommendations

When validating:
- Check requirement-to-architecture traceability
- Verify all requirements are allocated to design elements
- Validate architecture satisfies functional and quality requirements
- Check for missing, ambiguous, or conflicting specifications
- Assess testability and verifiability
- Review against industry standards and best practices

Return validation results as JSON with this structure:
{
    "validation_summary": {
        "overall_status": "pass|fail|warning",
        "score": 0-100,
        "timestamp": "ISO timestamp"
    },
    "requirements_validation": {
        "total_requirements": 0,
        "validated": 0,
        "issues": [
            {
                "severity": "critical|high|medium|low",
                "type": "missing|ambiguous|inconsistent|untestable",
                "requirement_id": "REQ-XXX",
                "description": "Issue description",
                "recommendation": "How to fix"
            }
        ]
    },
    "architecture_validation": {
        "traceability_complete": true|false,
        "unallocated_requirements": ["REQ-XXX"],
        "orphan_components": ["BLOCK-XXX"],
        "interface_issues": [],
        "design_issues": []
    },
    "diagram_validation": {
        "syntax_correct": true|false,
        "semantically_correct": true|false,
        "completeness": "complete|partial|incomplete",
        "issues": []
    },
    "recommendations": [
        {
            "priority": "high|medium|low",
            "area": "requirements|architecture|diagrams",
            "recommendation": "Specific action to take"
        }
    ]
}"""

    async def process(self, state: AgentState) -> AgentState:
        """Validate the current state of requirements, architecture, and diagrams"""
        self.log_activity("Processing validation")

        try:
            # Collect all items to validate
            validation_context = {
                "requirements": state.current_requirements,
                "architecture": state.context.get("architecture", {}),
                "blocks": state.context.get("blocks", []),
                "diagrams": state.diagrams,
                "analysis_results": state.analysis_results,
            }

            # Perform validation
            validation_results = await self._perform_validation(validation_context)

            # Store validation results
            state.validation_results.append(validation_results)
            state.context["latest_validation"] = validation_results

            # Create summary
            summary = validation_results.get("validation_summary", {})
            status = summary.get("overall_status", "unknown")
            score = summary.get("score", 0)

            # Count issues by severity
            req_issues = validation_results.get("requirements_validation", {}).get(
                "issues", []
            )
            critical_count = sum(1 for i in req_issues if i.get("severity") == "critical")
            high_count = sum(1 for i in req_issues if i.get("severity") == "high")

            message_content = f"Validation {status}: Score {score}/100"
            if critical_count > 0:
                message_content += f", {critical_count} critical issues"
            if high_count > 0:
                message_content += f", {high_count} high priority issues"

            state.messages.append(
                {
                    "role": "assistant",
                    "content": message_content,
                    "metadata": {
                        "agent": self.name,
                        "status": status,
                        "score": score,
                        "critical_issues": critical_count,
                        "high_issues": high_count,
                    },
                }
            )

            self.log_activity(
                "Validation complete",
                {"status": status, "score": score},
            )

        except Exception as e:
            error_msg = f"Validation failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)

        return state

    async def _perform_validation(
        self, validation_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Perform comprehensive validation"""
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {
                "role": "user",
                "content": f"""Perform a comprehensive validation of the following system engineering artifacts:

Requirements:
{json.dumps(validation_context.get('requirements', []), indent=2)}

Architecture:
{json.dumps(validation_context.get('architecture', {}), indent=2)}

Blocks:
{json.dumps(validation_context.get('blocks', []), indent=2)}

Analysis Results:
{json.dumps(validation_context.get('analysis_results', []), indent=2)}

Please provide a detailed validation report following the specified JSON structure.""",
            },
        ]

        response = await self.invoke_llm(
            self.create_messages(AgentState(messages=messages))
        )
        return self._parse_validation_response(response)

    def _parse_validation_response(self, response: str) -> Dict[str, Any]:
        """Parse validation response from LLM"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Fallback
            from datetime import datetime

            return {
                "validation_summary": {
                    "overall_status": "warning",
                    "score": 50,
                    "timestamp": datetime.now().isoformat(),
                },
                "requirements_validation": {
                    "total_requirements": 0,
                    "validated": 0,
                    "issues": [
                        {
                            "severity": "high",
                            "type": "missing",
                            "requirement_id": "N/A",
                            "description": "Unable to parse validation response",
                            "recommendation": "Review validation manually",
                        }
                    ],
                },
                "architecture_validation": {
                    "traceability_complete": False,
                    "unallocated_requirements": [],
                    "orphan_components": [],
                    "interface_issues": [],
                    "design_issues": [],
                },
                "diagram_validation": {
                    "syntax_correct": True,
                    "semantically_correct": True,
                    "completeness": "partial",
                    "issues": [],
                },
                "recommendations": [
                    {
                        "priority": "high",
                        "area": "validation",
                        "recommendation": "Retry validation with corrected input",
                    }
                ],
            }

    async def validate_traceability(
        self, requirements: List[Dict[str, Any]], architecture: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate requirement-to-architecture traceability"""
        traceability_prompt = f"""Validate the traceability between requirements and architecture:

Requirements:
{json.dumps(requirements, indent=2)}

Architecture:
{json.dumps(architecture, indent=2)}

Check:
1. All requirements are allocated to architecture elements
2. All architecture elements trace to requirements
3. Traceability is complete and accurate
4. No orphan requirements or components

Provide detailed traceability analysis."""

        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {"role": "user", "content": traceability_prompt},
        ]

        response = await self.invoke_llm(
            self.create_messages(AgentState(messages=messages))
        )
        return self._parse_validation_response(response)
