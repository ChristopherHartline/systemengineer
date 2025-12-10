"""
DoDAF Diagram Generator Agent
Specializes in generating DoDAF views (OV-1, OV-2, SV-1, etc.)
"""

import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

logger = logging.getLogger(__name__)


class DoDAFGenerator:
    """Generates DoDAF (Department of Defense Architecture Framework) diagrams"""

    def __init__(self):
        """Initialize the DoDAF generator"""
        self.supported_views = {
            "OV-1": "High-Level Operational Concept Graphic",
            "OV-2": "Operational Resource Flow Description",
            "OV-3": "Operational Resource Flow Matrix",
            "OV-4": "Organizational Relationships Chart",
            "OV-5": "Operational Activity Decomposition Tree",
            "SV-1": "Systems Interface Description",
            "SV-2": "Systems Resource Flow Description",
            "SV-4": "Systems Functionality Description",
        }

    def generate_ov1(
        self,
        system_description: str,
        stakeholders: Optional[List[str]] = None,
        context: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate OV-1: High-Level Operational Concept Graphic

        Args:
            system_description: Description of the system/capability
            stakeholders: List of key stakeholders
            context: Operational context

        Returns:
            Dictionary containing PlantUML code and metadata
        """
        logger.info("Generating OV-1 diagram")

        # Parse system description to extract key elements
        elements = self._parse_system_description(system_description)

        # Generate PlantUML code
        plantuml_code = self._generate_ov1_plantuml(
            elements, stakeholders or [], context or ""
        )

        return {
            "view_type": "OV-1",
            "view_name": "High-Level Operational Concept Graphic",
            "plantuml": plantuml_code,
            "elements": elements,
            "stakeholders": stakeholders or [],
            "context": context or "",
            "description": f"OV-1 diagram showing operational concept for: {system_description[:100]}",
        }

    def _parse_system_description(self, description: str) -> Dict[str, Any]:
        """Parse system description to extract key architectural elements"""
        elements = {
            "system_name": "System",
            "actors": [],
            "external_systems": [],
            "capabilities": [],
            "operational_nodes": [],
            "key_interactions": [],
        }

        # Simple keyword-based extraction
        lines = description.lower().split("\n")

        for line in lines:
            # Detect actors/users
            if any(word in line for word in ["user", "operator", "personnel", "actor"]):
                elements["actors"].append(line.strip())

            # Detect external systems
            if any(
                word in line
                for word in ["external", "interface", "third-party", "integrat"]
            ):
                elements["external_systems"].append(line.strip())

            # Detect capabilities
            if any(
                word in line
                for word in [
                    "capability",
                    "function",
                    "provide",
                    "enable",
                    "support",
                    "monitor",
                ]
            ):
                elements["capabilities"].append(line.strip())

            # Detect operational nodes
            if any(
                word in line
                for word in ["node", "component", "subsystem", "module", "service"]
            ):
                elements["operational_nodes"].append(line.strip())

        # If no specific elements found, create generic structure
        if not any(
            [
                elements["actors"],
                elements["external_systems"],
                elements["operational_nodes"],
            ]
        ):
            elements["actors"] = ["System Operator"]
            elements["operational_nodes"] = ["Core System"]
            elements["external_systems"] = ["External Interface"]
            elements["capabilities"] = ["Primary Capability"]

        return elements

    def _generate_ov1_plantuml(
        self, elements: Dict[str, Any], stakeholders: List[str], context: str
    ) -> str:
        """Generate PlantUML code for OV-1 diagram"""

        system_name = elements.get("system_name", "System")

        plantuml = "@startuml OV-1\n"
        plantuml += "!theme plain\n"
        plantuml += "title OV-1: High-Level Operational Concept Graphic\n\n"

        # Add context note if provided
        if context:
            plantuml += f'note top : "{context[:100]}..." as context_note\n\n'

        # Define styles
        plantuml += "skinparam {\n"
        plantuml += "  packageStyle rectangle\n"
        plantuml += "  backgroundColor white\n"
        plantuml += "  actorBorderColor #2C3E50\n"
        plantuml += "  actorBackgroundColor #3498DB\n"
        plantuml += "  componentBorderColor #27AE60\n"
        plantuml += "  componentBackgroundColor #2ECC71\n"
        plantuml += "  cloudBorderColor #E74C3C\n"
        plantuml += "  cloudBackgroundColor #EC7063\n"
        plantuml += "}\n\n"

        # Add actors/stakeholders
        if stakeholders:
            plantuml += "' Stakeholders\n"
            for i, stakeholder in enumerate(stakeholders[:5]):  # Limit to 5
                clean_name = self._sanitize_name(stakeholder)
                plantuml += f'actor "{stakeholder}" as stakeholder{i}\n'
            plantuml += "\n"

        # Add actors from description
        if elements["actors"]:
            plantuml += "' Operational Actors\n"
            for i, actor in enumerate(elements["actors"][:5]):
                clean_name = self._sanitize_name(actor)
                plantuml += f'actor "{actor[:30]}" as actor{i}\n'
            plantuml += "\n"

        # Add central system package
        plantuml += f"package \"{system_name}\" {{\n"

        # Add operational nodes
        if elements["operational_nodes"]:
            for i, node in enumerate(elements["operational_nodes"][:5]):
                clean_name = self._sanitize_name(node)
                plantuml += f'  component "{node[:30]}" as node{i}\n'
        else:
            plantuml += '  component "Core Operations" as core\n'

        # Add capabilities
        if elements["capabilities"]:
            plantuml += "\n"
            for i, cap in enumerate(elements["capabilities"][:5]):
                clean_name = self._sanitize_name(cap)
                plantuml += f'  component "{cap[:30]}" as cap{i}\n'

        plantuml += "}\n\n"

        # Add external systems
        if elements["external_systems"]:
            plantuml += "' External Systems\n"
            for i, ext_sys in enumerate(elements["external_systems"][:5]):
                clean_name = self._sanitize_name(ext_sys)
                plantuml += f'cloud "{ext_sys[:30]}" as ext{i}\n'
            plantuml += "\n"

        # Add relationships
        plantuml += "' Operational Flows\n"

        # Connect stakeholders to system
        if stakeholders:
            for i in range(min(len(stakeholders), 5)):
                plantuml += f"stakeholder{i} --> node0 : Interacts\n"

        # Connect actors to system
        if elements["actors"]:
            for i in range(min(len(elements["actors"]), 5)):
                if elements["operational_nodes"]:
                    plantuml += f"actor{i} --> node0 : Operates\n"
                else:
                    plantuml += f"actor{i} --> core : Operates\n"

        # Connect system to external systems
        if elements["external_systems"]:
            for i in range(min(len(elements["external_systems"]), 5)):
                if elements["operational_nodes"]:
                    plantuml += f"node0 --> ext{i} : Data Exchange\n"
                else:
                    plantuml += f"core --> ext{i} : Data Exchange\n"

        # Internal connections between nodes
        if len(elements["operational_nodes"]) > 1:
            plantuml += "\n' Internal Flows\n"
            for i in range(min(len(elements["operational_nodes"]) - 1, 4)):
                plantuml += f"node{i} ..> node{i+1}\n"

        # Add legend
        plantuml += "\n"
        plantuml += "legend right\n"
        plantuml += "  OV-1: High-Level Operational Concept\n"
        plantuml += "  ====\n"
        plantuml += "  Actors: System Operators/Users\n"
        plantuml += "  Components: Operational Nodes\n"
        plantuml += "  Clouds: External Systems\n"
        plantuml += "endlegend\n\n"

        plantuml += "@enduml\n"

        return plantuml

    def _sanitize_name(self, name: str) -> str:
        """Sanitize names for PlantUML identifiers"""
        import re

        # Remove special characters and replace spaces
        sanitized = re.sub(r"[^a-zA-Z0-9_]", "_", name.strip())
        return sanitized[:50]  # Limit length

    def generate_ov2(
        self, system_description: str, resource_flows: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Generate OV-2: Operational Resource Flow Description"""
        logger.info("Generating OV-2 diagram")

        plantuml = "@startuml OV-2\n"
        plantuml += "!theme plain\n"
        plantuml += "title OV-2: Operational Resource Flow Description\n\n"

        plantuml += "' This diagram shows resource flows between operational nodes\n\n"

        # Add operational nodes
        plantuml += 'rectangle "Node 1" as n1\n'
        plantuml += 'rectangle "Node 2" as n2\n'
        plantuml += 'rectangle "Node 3" as n3\n\n'

        # Add resource flows
        plantuml += "n1 -right-> n2 : Data Flow\n"
        plantuml += "n2 -down-> n3 : Control Flow\n"
        plantuml += "n3 -left-> n1 : Feedback\n\n"

        plantuml += "@enduml\n"

        return {
            "view_type": "OV-2",
            "view_name": "Operational Resource Flow Description",
            "plantuml": plantuml,
            "description": "OV-2 diagram showing operational resource flows",
        }

    def generate_sv1(
        self, system_description: str, interfaces: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Generate SV-1: Systems Interface Description"""
        logger.info("Generating SV-1 diagram")

        plantuml = "@startuml SV-1\n"
        plantuml += "!theme plain\n"
        plantuml += "title SV-1: Systems Interface Description\n\n"

        plantuml += "' This diagram shows system-to-system interfaces\n\n"

        # Add systems
        plantuml += 'component "System A" as sysA\n'
        plantuml += 'component "System B" as sysB\n'
        plantuml += 'database "Data Store" as db\n\n'

        # Add interfaces
        plantuml += "sysA -right-> sysB : API Interface\n"
        plantuml += "sysA -down-> db : CRUD\n"
        plantuml += "sysB -down-> db : Query\n\n"

        plantuml += "@enduml\n"

        return {
            "view_type": "SV-1",
            "view_name": "Systems Interface Description",
            "plantuml": plantuml,
            "description": "SV-1 diagram showing systems interfaces",
        }

    def get_supported_views(self) -> Dict[str, str]:
        """Get list of supported DoDAF views"""
        return self.supported_views
