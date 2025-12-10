from typing import Dict, Any, List, Optional
from pathlib import Path
from .base import BaseAgent
from models.base import AgentState, AgentRole
from langchain_core.messages import HumanMessage
import anthropic
import base64
import json
import os


class VLMInterpreterAgent(BaseAgent):
    """Agent responsible for interpreting diagrams and images using Vision Language Model"""

    def __init__(self):
        super().__init__(AgentRole.VLM_INTERPRETER)
        # Initialize Anthropic client for vision capabilities
        self.anthropic_client = anthropic.Anthropic(
            api_key=os.getenv("ANTHROPIC_API_KEY")
        )

    def get_system_prompt(self) -> str:
        return """You are an expert in analyzing and interpreting system engineering diagrams, including:
- SysML diagrams (Block Definition, Requirements, Activity, State Machine, etc.)
- UML diagrams
- Architecture diagrams
- Data flow diagrams
- Network diagrams

Your role is to:
1. Analyze diagram images and extract structured information
2. Identify diagram elements, relationships, and patterns
3. Validate diagram correctness and completeness
4. Compare diagrams with requirements and specifications
5. Suggest improvements and identify inconsistencies
6. Extract text, labels, and annotations from diagrams

When analyzing diagrams:
- Identify all diagram elements (blocks, states, activities, requirements, etc.)
- Map relationships and connections between elements
- Extract attributes, operations, and constraints
- Note any ambiguities or unclear elements
- Validate against standard notation (SysML, UML, etc.)
- Provide actionable feedback

Return your analysis as JSON with this structure:
{
    "diagram_type": "type of diagram identified",
    "elements": [
        {
            "type": "block|requirement|state|activity|etc",
            "id": "element identifier",
            "name": "element name",
            "attributes": {},
            "relationships": []
        }
    ],
    "relationships": [
        {
            "source": "element_id",
            "target": "element_id",
            "type": "composition|association|dependency|etc",
            "label": "relationship label"
        }
    ],
    "analysis": {
        "completeness": "assessment",
        "correctness": "assessment",
        "issues": ["list of identified issues"],
        "suggestions": ["improvement suggestions"]
    }
}"""

    async def process(self, state: AgentState) -> AgentState:
        """Process and interpret diagram images"""
        self.log_activity("Processing diagram interpretation")

        # Check if there are diagrams to analyze
        if not state.diagrams:
            state.messages.append(
                {
                    "role": "assistant",
                    "content": "No diagrams available to analyze. Please generate diagrams first.",
                }
            )
            return state

        # Analyze the most recent diagram
        latest_diagram = state.diagrams[-1]
        diagram_path = latest_diagram.get("path")

        if not diagram_path or not Path(diagram_path).exists():
            state.errors.append(f"Diagram file not found: {diagram_path}")
            return state

        try:
            # Analyze the diagram image
            analysis = await self._analyze_diagram_image(
                diagram_path, latest_diagram.get("type", "unknown")
            )

            # Store analysis results
            analysis_result = {
                "diagram_path": diagram_path,
                "diagram_type": latest_diagram.get("type"),
                "analysis": analysis,
                "timestamp": latest_diagram.get("timestamp"),
            }

            state.analysis_results.append(analysis_result)

            # Update context
            state.context["latest_diagram_analysis"] = analysis

            # Create summary message
            elements_count = len(analysis.get("elements", []))
            relationships_count = len(analysis.get("relationships", []))
            issues_count = len(analysis.get("analysis", {}).get("issues", []))

            summary = f"Analyzed diagram: found {elements_count} elements, {relationships_count} relationships"
            if issues_count > 0:
                summary += f", identified {issues_count} issues"

            state.messages.append(
                {
                    "role": "assistant",
                    "content": summary,
                    "metadata": {
                        "agent": self.name,
                        "elements": elements_count,
                        "relationships": relationships_count,
                        "issues": issues_count,
                    },
                }
            )

            self.log_activity(
                "Diagram analyzed",
                {
                    "elements": elements_count,
                    "relationships": relationships_count,
                },
            )

        except Exception as e:
            error_msg = f"Diagram interpretation failed: {str(e)}"
            self.logger.error(error_msg)
            state.errors.append(error_msg)

        return state

    async def _analyze_diagram_image(
        self, image_path: str, diagram_type: str
    ) -> Dict[str, Any]:
        """Analyze a diagram image using Claude's vision capabilities"""
        try:
            # Read and encode image
            with open(image_path, "rb") as image_file:
                image_data = base64.standard_b64encode(image_file.read()).decode("utf-8")

            # Determine media type
            image_extension = Path(image_path).suffix.lower()
            media_type_map = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".gif": "image/gif",
                ".webp": "image/webp",
            }
            media_type = media_type_map.get(image_extension, "image/png")

            # Create vision request
            message = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_data,
                                },
                            },
                            {
                                "type": "text",
                                "text": f"""Analyze this {diagram_type} diagram and extract all information.

{self.get_system_prompt()}

Provide a comprehensive analysis in the JSON format specified.""",
                            },
                        ],
                    }
                ],
            )

            # Parse response
            response_text = message.content[0].text
            return self._parse_analysis_response(response_text)

        except Exception as e:
            self.logger.error(f"Vision analysis failed: {e}")
            raise

    def _parse_analysis_response(self, response: str) -> Dict[str, Any]:
        """Parse the vision model response"""
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown
            import re

            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(1))

            # Fallback
            return {
                "diagram_type": "unknown",
                "elements": [],
                "relationships": [],
                "analysis": {
                    "completeness": "Unable to parse",
                    "correctness": "Unable to parse",
                    "issues": [],
                    "suggestions": [],
                },
            }

    async def compare_diagrams(
        self, diagram1_path: str, diagram2_path: str
    ) -> Dict[str, Any]:
        """Compare two diagrams and identify differences"""
        try:
            # Read both images
            with open(diagram1_path, "rb") as f1:
                image1_data = base64.standard_b64encode(f1.read()).decode("utf-8")
            with open(diagram2_path, "rb") as f2:
                image2_data = base64.standard_b64encode(f2.read()).decode("utf-8")

            # Create comparison request
            message = self.anthropic_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Compare these two diagrams and identify differences:",
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image1_data,
                                },
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/png",
                                    "data": image2_data,
                                },
                            },
                        ],
                    }
                ],
            )

            response_text = message.content[0].text
            return {"comparison": response_text}

        except Exception as e:
            self.logger.error(f"Diagram comparison failed: {e}")
            raise
