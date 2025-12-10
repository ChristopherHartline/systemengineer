import os
import subprocess
import hashlib
from typing import Dict, Any, Optional, List
from pathlib import Path
import aiofiles
from .base import BaseAgent
from models.base import AgentState, AgentRole, DiagramType
from models.sysml import BlockDefinition, Requirement, Activity, StateMachine
import json
import re


class DiagramGeneratorAgent(BaseAgent):
    """Agent responsible for generating PlantUML/SysML diagrams"""

    def __init__(self):
        super().__init__(AgentRole.DIAGRAM_GENERATOR)
        self.storage_path = Path(os.getenv("STORAGE_PATH", "./storage")) / "diagrams"
        self.storage_path.mkdir(parents=True, exist_ok=True)

    def get_system_prompt(self) -> str:
        return """You are a SysML/DoDAF diagram generation specialist. Your role is to:
1. Create accurate PlantUML code for SysML and DoDAF diagrams
2. Support Block Definition, Requirements, Activity, State Machine, and DoDAF operational views
3. Follow SysML v1.6 and DoDAF 2.0 notation standards
4. Generate clean, well-structured PlantUML syntax
5. Include proper stereotypes and relationships

## DoDAF Operational Views (OV):
- **OV-1 (High-Level Operational Concept)**: Shows the overall operational context and high-level description
  - Use PlantUML component or deployment diagrams
  - Show: mission scope, key operational nodes, external systems, information exchanges
  - Focus on: stakeholders, operational activities, information flows

- **OV-2 (Operational Resource Flow)**: Operational nodes and resource flows between them
  - Use PlantUML component diagrams with connections
  - Show: operational nodes (actors/systems), resource flows (data/materiel)

- **OV-4 (Organizational Relationships)**: Command structure and relationships
  - Use PlantUML class or component diagrams
  - Show: organizational units, command relationships, coordination

- **OV-5 (Operational Activity Model)**: Activities, inputs, outputs, and sequencing
  - Use PlantUML activity diagrams
  - Show: activities, decision points, flows

## DoDAF System Views (SV):
- **SV-1 (System Interface)**: System nodes and their interfaces
  - Use PlantUML component diagrams
  - Show: systems, interfaces, protocols

- **SV-2 (Systems Resource Flow)**: Systems and resource flows
  - Use PlantUML component diagrams with data flows

## Standard SysML Diagrams:
- **Block Definition Diagram (BDD)**: Use <<block>> stereotypes
- **Requirements Diagram**: Use <<requirement>> stereotypes
- **Activity Diagram**: Use standard activity syntax
- **State Machine**: Use state diagram syntax

When creating diagrams:
- Use appropriate stereotypes (<<block>>, <<requirement>>, <<operational>>, etc.)
- For DoDAF views, include title blocks noting the view type
- Include all requested elements and relationships
- Add clear labels and descriptions
- Ensure diagram readability and proper layout
- Follow modeling best practices

Return your response as JSON with keys: 'diagram_type', 'plantuml_code', 'title', 'description'"""

    async def process(self, state: AgentState) -> AgentState:
        """Process request to generate diagrams"""
        self.log_activity("Processing diagram generation request")

        # Extract diagram request from state
        last_message = state.messages[-1] if state.messages else {}
        request = last_message.get("content", "")

        # Determine what type of diagram to create
        diagram_type = self._identify_diagram_type(request, state)

        # Generate PlantUML code based on requirements
        plantuml_code = await self._generate_plantuml(
            diagram_type, request, state.current_requirements
        )

        # Save and render the diagram
        diagram_path = await self._save_and_render_diagram(
            plantuml_code, diagram_type, state.workflow_id
        )

        # Update state with generated diagram
        diagram_info = {
            "type": diagram_type.value,
            "path": str(diagram_path),
            "plantuml_code": plantuml_code,
            "timestamp": datetime.now().isoformat(),
        }

        state.diagrams.append(diagram_info)
        state.messages.append(
            {
                "role": "assistant",
                "content": f"Generated {diagram_type.value} diagram: {diagram_path}",
            }
        )

        return state

    def _identify_diagram_type(
        self, request: str, state: AgentState
    ) -> DiagramType:
        """Identify the type of diagram to generate"""
        request_lower = request.lower()

        # Check for DoDAF views first (more specific)
        if "ov-1" in request_lower or "ov1" in request_lower or "operational concept" in request_lower:
            return DiagramType.BLOCK_DEFINITION  # Use BDD for OV-1
        elif any(dodaf in request_lower for dodaf in ["ov-2", "ov2", "ov-4", "ov4", "ov-5", "ov5", "sv-1", "sv1", "sv-2", "sv2"]):
            return DiagramType.BLOCK_DEFINITION  # Use BDD for most DoDAF views
        # Standard SysML diagrams
        elif "block" in request_lower or "bdd" in request_lower:
            return DiagramType.BLOCK_DEFINITION
        elif "requirement" in request_lower or "req" in request_lower:
            return DiagramType.REQUIREMENTS
        elif "activity" in request_lower or "act" in request_lower:
            return DiagramType.ACTIVITY
        elif "state" in request_lower or "stm" in request_lower:
            return DiagramType.STATE_MACHINE
        else:
            # Default based on context
            if state.current_requirements:
                return DiagramType.REQUIREMENTS
            return DiagramType.BLOCK_DEFINITION

    async def _generate_plantuml(
        self,
        diagram_type: DiagramType,
        request: str,
        requirements: List[Dict[str, Any]],
    ) -> str:
        """Generate PlantUML code using LLM"""
        messages = [
            {"role": "system", "content": self.get_system_prompt()},
            {
                "role": "user",
                "content": f"""Create a {diagram_type.value} diagram.
                Request: {request}
                Current Requirements: {json.dumps(requirements, indent=2) if requirements else 'None'}
                """,
            },
        ]

        llm_response = await self.invoke_llm(self.create_messages({"messages": messages}))

        # Extract PlantUML code from response
        try:
            response_data = json.loads(llm_response)
            return response_data.get("plantuml_code", "")
        except:
            # If not JSON, try to extract PlantUML code directly
            return self._extract_plantuml_code(llm_response)

    def _extract_plantuml_code(self, text: str) -> str:
        """Extract PlantUML code from text response"""
        # Look for @startuml ... @enduml blocks
        pattern = r"@startuml.*?@enduml"
        matches = re.findall(pattern, text, re.DOTALL)
        if matches:
            return matches[0]

        # If no blocks found, return cleaned text
        return text.strip()

    async def _save_and_render_diagram(
        self, plantuml_code: str, diagram_type: DiagramType, workflow_id: str
    ) -> Path:
        """Save PlantUML code and render to image"""
        # Generate unique filename
        content_hash = hashlib.md5(plantuml_code.encode()).hexdigest()[:8]
        base_name = f"{diagram_type.value}_{workflow_id}_{content_hash}"

        # Save PlantUML source
        puml_path = self.storage_path / f"{base_name}.puml"
        async with aiofiles.open(puml_path, "w") as f:
            await f.write(plantuml_code)

        # Render to PNG using PlantUML
        png_path = self.storage_path / f"{base_name}.png"
        await self._render_plantuml(puml_path, png_path)

        return png_path

    async def _render_plantuml(self, input_path: Path, output_path: Path):
        """Render PlantUML file to image"""
        try:
            # Try local PlantUML JAR first
            jar_path = os.getenv("PLANTUML_JAR_PATH")
            if jar_path and Path(jar_path).exists():
                cmd = ["java", "-jar", jar_path, "-tpng", str(input_path)]
                subprocess.run(cmd, check=True, capture_output=True)
            else:
                # Fall back to PlantUML server
                server_url = os.getenv(
                    "PLANTUML_SERVER_URL", "http://www.plantuml.com/plantuml"
                )
                # Implementation for server rendering would go here
                self.logger.warning(
                    "PlantUML JAR not found, server rendering not implemented yet"
                )
        except Exception as e:
            self.logger.error(f"Failed to render PlantUML: {e}")

    def create_block_definition_template(self) -> str:
        """Create a template for Block Definition Diagram"""
        return """@startuml
!define SYSML_SKINPARAM
skinparam componentStyle uml2

package "System Architecture" <<Frame>> {
    class "System" <<block>> {
        -- values --
        id: String
        name: String
        -- parts --
        subsystem1: Subsystem1
        subsystem2: Subsystem2
        -- operations --
        initialize()
        process()
    }

    class "Subsystem1" <<block>> {
        -- values --
        id: String
        status: Status
        -- operations --
        execute()
    }

    class "Subsystem2" <<block>> {
        -- values --
        id: String
        configuration: Config
        -- operations --
        configure()
        run()
    }

    System *-- Subsystem1 : composition
    System *-- Subsystem2 : composition
}
@enduml"""

    def create_requirements_template(self) -> str:
        """Create a template for Requirements Diagram"""
        return """@startuml
!define SYSML_SKINPARAM
skinparam componentStyle uml2

package "System Requirements" <<Frame>> {
    object "REQ001: System Performance" <<requirement>> {
        text = "System shall process 1000 requests/second"
        id = "REQ001"
        priority = "High"
        verifyMethod = "Test"
    }

    object "REQ002: System Availability" <<requirement>> {
        text = "System shall maintain 99.9% uptime"
        id = "REQ002"
        priority = "High"
        verifyMethod = "Analysis"
    }

    object "REQ003: Response Time" <<requirement>> {
        text = "System shall respond within 100ms"
        id = "REQ003"
        priority = "Medium"
        verifyMethod = "Test"
    }

    REQ001 ..> REQ003 : <<deriveReqt>>
    REQ002 ..> REQ001 : <<refine>>
}
@enduml"""

    def create_activity_template(self) -> str:
        """Create a template for Activity Diagram"""
        return """@startuml
start
:Initialize System;

if (Configuration Valid?) then (yes)
    :Load Configuration;
    :Start Services;

    fork
        :Process Requests;
    fork again
        :Monitor System;
    end fork

    :Log Activities;
else (no)
    :Report Error;
    :Use Default Config;
endif

:Shutdown;
stop
@enduml"""

    def create_state_machine_template(self) -> str:
        """Create a template for State Machine Diagram"""
        return """@startuml
[*] --> Idle

Idle --> Initializing : start
Initializing --> Ready : initialized
Ready --> Processing : request received
Processing --> Ready : complete
Processing --> Error : fault
Error --> Ready : reset
Ready --> Shutdown : stop
Shutdown --> [*]

Idle : entry / resetSystem()
Initializing : entry / loadConfig()
Processing : do / handleRequest()
Error : entry / logError()
@enduml"""


from datetime import datetime