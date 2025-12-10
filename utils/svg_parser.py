"""SVG Parser for extracting UML/SysML components and relationships"""

import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
import html


class ComponentType(Enum):
    """Types of components found in diagrams"""
    COMPONENT = "component"
    SUBSYSTEM = "subsystem"
    EXTERNAL = "external"
    INTERFACE = "interface"
    UTILITY = "utility"
    MIDDLEWARE = "middleware"


class RelationType(Enum):
    """Types of relationships between components"""
    DEPENDENCY = "dependency"
    PROVIDES = "provides"
    REQUIRES = "requires"
    COMPOSITION = "composition"
    ASSOCIATION = "association"
    USE = "use"
    PUBLISH = "publish"
    FEED = "feed"


@dataclass
class Component:
    """Represents a component extracted from SVG"""
    id: str
    name: str
    component_type: ComponentType
    stereotype: str
    x: float
    y: float
    width: float
    height: float
    description: Optional[str] = None
    operations: List[str] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    layer: Optional[str] = None


@dataclass
class Relationship:
    """Represents a relationship between components"""
    source_id: str
    target_id: str
    relation_type: RelationType
    label: Optional[str] = None
    stereotype: Optional[str] = None


@dataclass
class Layer:
    """Represents a layer/grouping of components"""
    id: str
    name: str
    description: Optional[str] = None
    components: List[str] = field(default_factory=list)
    x: float = 0
    y: float = 0
    width: float = 0
    height: float = 0


class SVGParser:
    """Parser for extracting UML/SysML structure from SVG diagrams"""

    def __init__(self):
        self.components: Dict[str, Component] = {}
        self.relationships: List[Relationship] = []
        self.layers: Dict[str, Layer] = {}
        self.title: str = ""
        self.description: str = ""

    def parse(self, svg_path: str) -> Dict[str, Any]:
        """Parse SVG file and extract structure"""
        # Read and preprocess the SVG to handle special characters
        with open(svg_path, 'r', encoding='utf-8') as f:
            svg_content = f.read()

        # Fix common XML issues
        # Remove problematic unicode angle quotes
        svg_content = svg_content.replace('«', '').replace('»', '')
        # Escape unescaped ampersands (but not ones already part of entities)
        import re
        # Replace & that are not part of XML entities
        svg_content = re.sub(r'&(?![a-zA-Z]+;|#[0-9]+;|#x[0-9a-fA-F]+;)', '&amp;', svg_content)

        # Parse the preprocessed content
        root = ET.fromstring(svg_content)

        # Remove namespace if present
        if '}' in root.tag:
            namespace = root.tag.split('}')[0] + '}'
        else:
            namespace = ''

        self._extract_title(root, namespace)
        self._extract_layers(root, namespace)
        self._extract_components(root, namespace)
        self._extract_relationships(root, namespace)

        return self.to_dict()

    def _extract_title(self, root: ET.Element, ns: str):
        """Extract diagram title and description"""
        # Look for text elements near the top of the diagram
        for text in root.findall(f'.//{ns}text'):
            y = float(text.get('y', 0))
            content = ''.join(text.itertext()).strip()

            if y < 100:  # Title area
                if 'UML' in content or 'SysML' in content or 'Diagram' in content:
                    if not self.title:
                        self.title = content
                    elif not self.description:
                        self.description = content

    def _extract_layers(self, root: ET.Element, ns: str):
        """Extract layers/groups from SVG"""
        for group in root.findall(f'.//{ns}g'):
            group_id = group.get('id', '')

            if 'layer' in group_id:
                # Find the layer's bounding rect and title
                layer_rect = group.find(f'{ns}rect')
                layer_text = group.find(f'{ns}text')

                if layer_rect is not None:
                    layer = Layer(
                        id=group_id,
                        name=layer_text.text.strip() if layer_text is not None else group_id,
                        x=float(layer_rect.get('x', 0)),
                        y=float(layer_rect.get('y', 0)),
                        width=float(layer_rect.get('width', 0)),
                        height=float(layer_rect.get('height', 0))
                    )
                    self.layers[group_id] = layer

    def _extract_components(self, root: ET.Element, ns: str):
        """Extract components from SVG groups"""
        for group in root.findall(f'.//{ns}g'):
            component_id = group.get('id', '')

            # Skip layer groups
            if 'layer' in component_id or not component_id:
                continue

            # Find the component's rectangle
            rect = group.find(f'{ns}rect')
            if rect is None:
                continue

            # Extract text elements
            texts = [t.text.strip() for t in group.findall(f'{ns}text') if t.text]

            if not texts:
                continue

            # Parse component information
            stereotype = self._extract_stereotype(texts)
            name = self._extract_name(texts)
            operations, attributes = self._extract_operations_and_attributes(texts)
            component_type = self._determine_component_type(stereotype, texts)
            description = self._extract_description(texts)

            # Determine which layer this component belongs to
            comp_x = float(rect.get('x', 0))
            comp_y = float(rect.get('y', 0))
            layer_id = self._find_layer_for_component(comp_x, comp_y)

            component = Component(
                id=component_id,
                name=name,
                component_type=component_type,
                stereotype=stereotype,
                x=comp_x,
                y=comp_y,
                width=float(rect.get('width', 0)),
                height=float(rect.get('height', 0)),
                description=description,
                operations=operations,
                attributes=attributes,
                layer=layer_id
            )

            self.components[component_id] = component

            # Add component to its layer
            if layer_id and layer_id in self.layers:
                self.layers[layer_id].components.append(component_id)

    def _extract_stereotype(self, texts: List[str]) -> str:
        """Extract stereotype from text elements"""
        for text in texts:
            if text.startswith('«') and text.endswith('»'):
                return text.strip('«»')
        return "component"

    def _extract_name(self, texts: List[str]) -> str:
        """Extract component name"""
        # Name is usually the largest or boldest text, or comes after stereotype
        for i, text in enumerate(texts):
            if text.startswith('«') and i + 1 < len(texts):
                return texts[i + 1]

        # Fallback: return first non-stereotype text
        for text in texts:
            if not text.startswith('«'):
                return text

        return "Unknown"

    def _extract_description(self, texts: List[str]) -> Optional[str]:
        """Extract component description"""
        for text in texts:
            if any(keyword in text for keyword in ['Driver', 'Monitor', 'Manager', 'Pub', 'Sub']):
                return text
        return None

    def _extract_operations_and_attributes(self, texts: List[str]) -> Tuple[List[str], List[str]]:
        """Extract operations and attributes from text"""
        operations = []
        attributes = []

        for text in texts:
            # Operations usually have parentheses
            if '(' in text and ')' in text:
                operations.append(text.strip('+ - '))
            # Attributes usually have colons
            elif ':' in text and not text.startswith('«'):
                attributes.append(text.strip('+ - '))

        return operations, attributes

    def _determine_component_type(self, stereotype: str, texts: List[str]) -> ComponentType:
        """Determine component type from stereotype and context"""
        stereotype_lower = stereotype.lower()

        if 'external' in stereotype_lower:
            return ComponentType.EXTERNAL
        elif 'subsystem' in stereotype_lower:
            return ComponentType.SUBSYSTEM
        elif 'interface' in stereotype_lower:
            return ComponentType.INTERFACE
        elif 'utility' in stereotype_lower:
            return ComponentType.UTILITY
        elif 'middleware' in stereotype_lower:
            return ComponentType.MIDDLEWARE
        else:
            return ComponentType.COMPONENT

    def _find_layer_for_component(self, x: float, y: float) -> Optional[str]:
        """Find which layer a component belongs to based on position"""
        for layer_id, layer in self.layers.items():
            if (layer.x <= x <= layer.x + layer.width and
                layer.y <= y <= layer.y + layer.height):
                return layer_id
        return None

    def _extract_relationships(self, root: ET.Element, ns: str):
        """Extract relationships from SVG paths"""
        for path in root.findall(f'.//{ns}path'):
            # Check for relationship markers
            marker_end = path.get('marker-end', '')
            stroke_dash = path.get('stroke-dasharray', '')

            # Look for nearby text labels
            d = path.get('d', '')
            label = self._find_nearby_text(root, ns, d)

            # Determine relationship type
            if 'dependency' in marker_end:
                rel_type = RelationType.DEPENDENCY
            elif stroke_dash and 'use' in (label or '').lower():
                rel_type = RelationType.USE
            elif 'publish' in (label or '').lower():
                rel_type = RelationType.PUBLISH
            elif 'feed' in (label or '').lower():
                rel_type = RelationType.FEED
            else:
                rel_type = RelationType.ASSOCIATION

            # Extract stereotype from label
            stereotype = None
            if label and '«' in label:
                stereotype = label.split('«')[1].split('»')[0] if '»' in label else None

            # Try to identify source and target components
            # This is a simplified heuristic - would need more sophisticated path analysis
            source_id, target_id = self._identify_relationship_endpoints(d)

            if source_id and target_id:
                relationship = Relationship(
                    source_id=source_id,
                    target_id=target_id,
                    relation_type=rel_type,
                    label=label,
                    stereotype=stereotype
                )
                self.relationships.append(relationship)

    def _find_nearby_text(self, root: ET.Element, ns: str, path_d: str) -> Optional[str]:
        """Find text labels near a path"""
        # Extract approximate position from path
        # This is simplified - real implementation would need proper path parsing
        for text in root.findall(f'.//{ns}text'):
            content = ''.join(text.itertext()).strip()
            if content and any(keyword in content.lower() for keyword in
                             ['use', 'publish', 'feed', 'configure', 'provides', 'requires']):
                return content
        return None

    def _identify_relationship_endpoints(self, path_d: str) -> Tuple[Optional[str], Optional[str]]:
        """Identify source and target components from path"""
        # This is a simplified placeholder
        # Real implementation would parse SVG path and find intersecting components
        # For now, we'll leave this as a TODO for geometric analysis
        return None, None

    def to_dict(self) -> Dict[str, Any]:
        """Convert parsed structure to dictionary"""
        return {
            'title': self.title,
            'description': self.description,
            'layers': [
                {
                    'id': layer.id,
                    'name': layer.name,
                    'description': layer.description,
                    'components': layer.components,
                    'bounds': {
                        'x': layer.x,
                        'y': layer.y,
                        'width': layer.width,
                        'height': layer.height
                    }
                }
                for layer in self.layers.values()
            ],
            'components': [
                {
                    'id': comp.id,
                    'name': comp.name,
                    'type': comp.component_type.value,
                    'stereotype': comp.stereotype,
                    'description': comp.description,
                    'operations': comp.operations,
                    'attributes': comp.attributes,
                    'layer': comp.layer,
                    'bounds': {
                        'x': comp.x,
                        'y': comp.y,
                        'width': comp.width,
                        'height': comp.height
                    }
                }
                for comp in self.components.values()
            ],
            'relationships': [
                {
                    'source': rel.source_id,
                    'target': rel.target_id,
                    'type': rel.relation_type.value,
                    'label': rel.label,
                    'stereotype': rel.stereotype
                }
                for rel in self.relationships
            ]
        }


def parse_svg(svg_path: str) -> Dict[str, Any]:
    """Convenience function to parse SVG file"""
    parser = SVGParser()
    return parser.parse(svg_path)
