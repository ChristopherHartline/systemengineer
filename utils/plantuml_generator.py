"""PlantUML SysML Generator from parsed SVG structure"""

from typing import Dict, Any, List, Set

try:
    from .svg_parser import ComponentType, RelationType
except ImportError:
    from svg_parser import ComponentType, RelationType


class PlantUMLGenerator:
    """Generate PlantUML SysML code from parsed diagram structure"""

    def __init__(self):
        self.components_by_layer: Dict[str, List[Dict[str, Any]]] = {}
        self.processed_relationships: Set[tuple] = set()

    def generate(self, parsed_structure: Dict[str, Any], output_path: str):
        """Generate PlantUML file from parsed structure"""
        lines = []

        # Header
        lines.append("@startuml")
        lines.append("")

        # Title
        if parsed_structure.get('title'):
            lines.append(f"title {parsed_structure['title']}")
            lines.append("")

        # Styling
        lines.extend(self._generate_styling())
        lines.append("")

        # Group components by layer
        self._group_components_by_layer(parsed_structure)

        # Generate layers and components
        for layer in parsed_structure.get('layers', []):
            layer_code = self._generate_layer(layer, parsed_structure)
            if layer_code:
                lines.extend(layer_code)
                lines.append("")

        # Generate standalone components (not in any layer)
        standalone = self._get_standalone_components(parsed_structure)
        if standalone:
            lines.append("' Standalone Components")
            for component in standalone:
                lines.extend(self._generate_component(component))
                lines.append("")

        # Generate relationships
        lines.append("' Relationships")
        for relationship in parsed_structure.get('relationships', []):
            rel_code = self._generate_relationship(relationship, parsed_structure)
            if rel_code:
                lines.append(rel_code)

        # Footer
        lines.append("")
        lines.append("@enduml")

        # Write to file
        content = '\n'.join(lines)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return content

    def _generate_styling(self) -> List[str]:
        """Generate PlantUML styling directives"""
        return [
            "!define SYSML_COMPONENT",
            "skinparam componentStyle rectangle",
            "skinparam backgroundColor #FFFFFF",
            "skinparam shadowing false",
            "",
            "' Color scheme",
            "skinparam package {",
            "  BorderColor #666666",
            "  FontSize 14",
            "  FontStyle bold",
            "}",
            "",
            "skinparam component {",
            "  BorderColor #666666",
            "  FontSize 12",
            "}",
        ]

    def _group_components_by_layer(self, parsed_structure: Dict[str, Any]):
        """Group components by their layer"""
        self.components_by_layer.clear()

        for component in parsed_structure.get('components', []):
            layer_id = component.get('layer')
            if layer_id:
                if layer_id not in self.components_by_layer:
                    self.components_by_layer[layer_id] = []
                self.components_by_layer[layer_id].append(component)

    def _generate_layer(self, layer: Dict[str, Any], parsed_structure: Dict[str, Any]) -> List[str]:
        """Generate PlantUML code for a layer/package"""
        layer_id = layer['id']
        components = self.components_by_layer.get(layer_id, [])

        if not components:
            return []

        lines = []
        layer_name = layer['name'].replace('\n', ' ')

        # Determine package style based on layer type
        stereotype = self._get_layer_stereotype(layer_name)

        lines.append(f"package \"{layer_name}\" {stereotype} {{")

        # Add layer description if available
        if layer.get('description'):
            lines.append(f"  note as N_{self._sanitize_id(layer_id)}")
            lines.append(f"    {layer['description']}")
            lines.append("  end note")
            lines.append("")

        # Add components
        for component in components:
            comp_lines = self._generate_component(component, indent=2)
            lines.extend(comp_lines)

        lines.append("}")

        return lines

    def _get_layer_stereotype(self, layer_name: str) -> str:
        """Get stereotype for layer based on name"""
        layer_lower = layer_name.lower()

        if 'external' in layer_lower or 'hardware' in layer_lower:
            return "<<external>> #FFE6CC"
        elif 'middleware' in layer_lower:
            return "<<middleware>> #DAE8FC"
        elif 'interface' in layer_lower or 'abstraction' in layer_lower:
            return "<<interface>> #E1BEE7"
        elif 'fusion' in layer_lower or 'core' in layer_lower:
            return "<<subsystem>> #D5E8D4"
        elif 'output' in layer_lower:
            return "<<external>> #F8CECC"
        elif 'support' in layer_lower or 'training' in layer_lower:
            return "<<support>> #F5F5F5"
        elif 'config' in layer_lower:
            return "<<configuration>> #FFF2CC"
        else:
            return ""

    def _generate_component(self, component: Dict[str, Any], indent: int = 0) -> List[str]:
        """Generate PlantUML code for a component"""
        lines = []
        prefix = "  " * indent

        comp_id = self._sanitize_id(component['id'])
        comp_name = component['name'].replace('\n', ' ')
        stereotype = component.get('stereotype', 'component')

        # Determine if this should be a component or a class
        has_operations = bool(component.get('operations'))
        has_attributes = bool(component.get('attributes'))

        if has_operations or has_attributes:
            # Use class notation for components with operations/attributes
            lines.append(f"{prefix}class \"{comp_name}\" as {comp_id} <<{stereotype}>> {{")

            # Add attributes
            if has_attributes:
                lines.append(f"{prefix}  -- values --")
                for attr in component['attributes']:
                    lines.append(f"{prefix}  {attr}")

            # Add operations
            if has_operations:
                lines.append(f"{prefix}  -- operations --")
                for op in component['operations']:
                    lines.append(f"{prefix}  {op}")

            lines.append(f"{prefix}}}")
        else:
            # Simple component notation
            comp_color = self._get_component_color(component['type'])
            lines.append(f"{prefix}component \"{comp_name}\" as {comp_id} <<{stereotype}>> {comp_color}")

            # Add description as note if available
            if component.get('description'):
                desc = component['description'].replace('\n', ' ')
                lines.append(f"{prefix}note right of {comp_id} : {desc}")

        return lines

    def _get_component_color(self, comp_type: str) -> str:
        """Get color for component based on type"""
        if comp_type == ComponentType.EXTERNAL.value:
            return "#FFE6CC"
        elif comp_type == ComponentType.SUBSYSTEM.value:
            return "#D5E8D4"
        elif comp_type == ComponentType.INTERFACE.value:
            return "#E1BEE7"
        elif comp_type == ComponentType.MIDDLEWARE.value:
            return "#DAE8FC"
        elif comp_type == ComponentType.UTILITY.value:
            return "#F5F5F5"
        else:
            return "#D5E8D4"

    def _get_standalone_components(self, parsed_structure: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get components that are not assigned to any layer"""
        standalone = []
        for component in parsed_structure.get('components', []):
            if not component.get('layer'):
                standalone.append(component)
        return standalone

    def _generate_relationship(self, relationship: Dict[str, Any], parsed_structure: Dict[str, Any]) -> str:
        """Generate PlantUML code for a relationship"""
        source = relationship.get('source')
        target = relationship.get('target')

        if not source or not target:
            return ""

        # Check if we've already processed this relationship
        rel_key = (source, target, relationship.get('type'))
        if rel_key in self.processed_relationships:
            return ""
        self.processed_relationships.add(rel_key)

        source_id = self._sanitize_id(source)
        target_id = self._sanitize_id(target)
        rel_type = relationship.get('type', RelationType.ASSOCIATION.value)

        # Get PlantUML arrow syntax
        arrow = self._get_relationship_arrow(rel_type)

        # Build label
        label = ""
        if relationship.get('stereotype'):
            label = f"<<{relationship['stereotype']}>>"
        if relationship.get('label'):
            rel_label = relationship['label'].replace('«', '<<').replace('»', '>>')
            label = f"{label} {rel_label}" if label else rel_label

        label_part = f" : {label}" if label else ""

        return f"{source_id} {arrow} {target_id}{label_part}"

    def _get_relationship_arrow(self, rel_type: str) -> str:
        """Get PlantUML arrow syntax for relationship type"""
        if rel_type == RelationType.DEPENDENCY.value:
            return "..>"
        elif rel_type == RelationType.USE.value:
            return "..>"
        elif rel_type == RelationType.COMPOSITION.value:
            return "*--"
        elif rel_type == RelationType.AGGREGATION.value:
            return "o--"
        elif rel_type == RelationType.ASSOCIATION.value:
            return "-->"
        elif rel_type == RelationType.PROVIDES.value:
            return "--()"
        elif rel_type == RelationType.REQUIRES.value:
            return "()--"
        elif rel_type == RelationType.PUBLISH.value:
            return "..>"
        elif rel_type == RelationType.FEED.value:
            return "-->"
        else:
            return "-->"

    def _sanitize_id(self, component_id: str) -> str:
        """Sanitize component ID for PlantUML"""
        # Remove invalid characters and ensure valid identifier
        sanitized = component_id.replace('-', '_').replace(' ', '_')
        sanitized = ''.join(c for c in sanitized if c.isalnum() or c == '_')

        # Ensure it doesn't start with a number
        if sanitized and sanitized[0].isdigit():
            sanitized = f"comp_{sanitized}"

        return sanitized or "component"


def generate_plantuml(parsed_structure: Dict[str, Any], output_path: str) -> str:
    """Convenience function to generate PlantUML file"""
    generator = PlantUMLGenerator()
    return generator.generate(parsed_structure, output_path)
