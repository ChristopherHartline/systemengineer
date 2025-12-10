"""Draw.io XML Generator from parsed SVG structure"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Any, List
import zlib
import base64
import urllib.parse

try:
    from .svg_parser import ComponentType, RelationType
except ImportError:
    from svg_parser import ComponentType, RelationType


class DrawioGenerator:
    """Generate Draw.io XML from parsed diagram structure"""

    def __init__(self):
        self.component_id_map: Dict[str, str] = {}
        self.next_id = 1

    def generate(self, parsed_structure: Dict[str, Any], output_path: str):
        """Generate Draw.io XML file from parsed structure"""
        # Create root mxfile element
        mxfile = ET.Element('mxfile', {
            'host': 'app.diagrams.net',
            'modified': '2024-01-01T00:00:00.000Z',
            'agent': 'SystemEngineer SVG Converter',
            'version': '22.1.0',
            'type': 'device'
        })

        # Create diagram element
        diagram = ET.SubElement(mxfile, 'diagram', {
            'id': 'diagram1',
            'name': parsed_structure.get('title', 'Component Diagram')
        })

        # Create mxGraphModel
        graph_model = ET.SubElement(diagram, 'mxGraphModel', {
            'dx': '1434',
            'dy': '790',
            'grid': '1',
            'gridSize': '10',
            'guides': '1',
            'tooltips': '1',
            'connect': '1',
            'arrows': '1',
            'fold': '1',
            'page': '1',
            'pageScale': '1',
            'pageWidth': '1600',
            'pageHeight': '1400',
            'math': '0',
            'shadow': '0'
        })

        # Create root element
        root = ET.SubElement(graph_model, 'root')
        ET.SubElement(root, 'mxCell', {'id': '0'})
        ET.SubElement(root, 'mxCell', {'id': '1', 'parent': '0'})

        # Add layers as containers
        layer_map = {}
        for layer in parsed_structure.get('layers', []):
            layer_cell = self._create_layer_cell(root, layer)
            layer_map[layer['id']] = layer_cell.get('id')

        # Add components
        for component in parsed_structure.get('components', []):
            parent_id = layer_map.get(component.get('layer', ''), '1')
            self._create_component_cell(root, component, parent_id)

        # Add relationships
        for relationship in parsed_structure.get('relationships', []):
            self._create_relationship_cell(root, relationship)

        # Convert to string and format
        xml_str = self._prettify(mxfile)

        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(xml_str)

    def _get_next_id(self) -> str:
        """Get next unique ID"""
        id_str = f"id{self.next_id}"
        self.next_id += 1
        return id_str

    def _create_layer_cell(self, root: ET.Element, layer: Dict[str, Any]) -> ET.Element:
        """Create a Draw.io cell for a layer/container"""
        cell_id = self._get_next_id()
        bounds = layer.get('bounds', {})

        # Determine style based on layer type
        style = self._get_layer_style(layer['name'])

        cell = ET.SubElement(root, 'mxCell', {
            'id': cell_id,
            'value': layer['name'],
            'style': style,
            'vertex': '1',
            'parent': '1'
        })

        ET.SubElement(cell, 'mxGeometry', {
            'x': str(bounds.get('x', 0)),
            'y': str(bounds.get('y', 0)),
            'width': str(bounds.get('width', 200)),
            'height': str(bounds.get('height', 100)),
            'as': 'geometry'
        })

        return cell

    def _get_layer_style(self, layer_name: str) -> str:
        """Get Draw.io style for layer based on name"""
        layer_lower = layer_name.lower()

        if 'external' in layer_lower or 'hardware' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#ffe6cc;strokeColor=#d79b00;')
        elif 'middleware' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#dae8fc;strokeColor=#6c8ebf;')
        elif 'fusion' in layer_lower or 'core' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#d5e8d4;strokeColor=#82b366;')
        elif 'support' in layer_lower or 'training' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#f5f5f5;strokeColor=#666666;')
        elif 'output' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#f8cecc;strokeColor=#b85450;')
        elif 'config' in layer_lower:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;fillColor=#fff2cc;strokeColor=#d6b656;')
        else:
            return ('swimlane;fontStyle=1;childLayout=stackLayout;horizontal=1;startSize=30;'
                   'horizontalStack=0;resizeParent=1;resizeParentMax=0;resizeLast=0;'
                   'collapsible=1;marginBottom=0;')

    def _create_component_cell(self, root: ET.Element, component: Dict[str, Any], parent_id: str):
        """Create a Draw.io cell for a component"""
        cell_id = self._get_next_id()
        self.component_id_map[component['id']] = cell_id

        bounds = component.get('bounds', {})

        # Build component label
        label = f"«{component['stereotype']}»\n{component['name']}"
        if component.get('description'):
            label += f"\n{component['description']}"

        # Add operations and attributes
        if component.get('operations'):
            label += "\n---"
            for op in component['operations'][:3]:  # Limit to 3 for space
                label += f"\n{op}"

        if component.get('attributes'):
            label += "\n---"
            for attr in component['attributes'][:3]:  # Limit to 3 for space
                label += f"\n{attr}"

        # Get style based on component type
        style = self._get_component_style(component)

        cell = ET.SubElement(root, 'mxCell', {
            'id': cell_id,
            'value': label,
            'style': style,
            'vertex': '1',
            'parent': parent_id
        })

        ET.SubElement(cell, 'mxGeometry', {
            'x': str(bounds.get('x', 0)),
            'y': str(bounds.get('y', 0)),
            'width': str(max(bounds.get('width', 180), 180)),
            'height': str(max(bounds.get('height', 60), 60)),
            'as': 'geometry'
        })

    def _get_component_style(self, component: Dict[str, Any]) -> str:
        """Get Draw.io style for component based on type"""
        comp_type = component['type']
        base_style = 'rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=top;'

        if comp_type == ComponentType.EXTERNAL.value:
            return base_style + 'fillColor=#ffe6cc;strokeColor=#d79b00;fontStyle=1;'
        elif comp_type == ComponentType.SUBSYSTEM.value:
            return base_style + 'fillColor=#d5e8d4;strokeColor=#82b366;fontStyle=1;'
        elif comp_type == ComponentType.INTERFACE.value:
            return base_style + 'fillColor=#e1d5e7;strokeColor=#9673a6;fontStyle=1;'
        elif comp_type == ComponentType.MIDDLEWARE.value:
            return base_style + 'fillColor=#dae8fc;strokeColor=#6c8ebf;fontStyle=1;'
        elif comp_type == ComponentType.UTILITY.value:
            return base_style + 'fillColor=#f5f5f5;strokeColor=#666666;fontStyle=0;'
        else:
            return base_style + 'fillColor=#d5e8d4;strokeColor=#82b366;fontStyle=0;'

    def _create_relationship_cell(self, root: ET.Element, relationship: Dict[str, Any]):
        """Create a Draw.io cell for a relationship"""
        cell_id = self._get_next_id()

        source_id = self.component_id_map.get(relationship['source'])
        target_id = self.component_id_map.get(relationship['target'])

        if not source_id or not target_id:
            return  # Skip if endpoints not found

        # Get style based on relationship type
        style = self._get_relationship_style(relationship)

        # Build label
        label = relationship.get('label', '')
        if relationship.get('stereotype'):
            label = f"«{relationship['stereotype']}»" if not label else f"«{relationship['stereotype']}» {label}"

        cell = ET.SubElement(root, 'mxCell', {
            'id': cell_id,
            'value': label,
            'style': style,
            'edge': '1',
            'parent': '1',
            'source': source_id,
            'target': target_id
        })

        ET.SubElement(cell, 'mxGeometry', {
            'relative': '1',
            'as': 'geometry'
        })

    def _get_relationship_style(self, relationship: Dict[str, Any]) -> str:
        """Get Draw.io style for relationship based on type"""
        rel_type = relationship['type']
        base_style = 'edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;html=1;'

        if rel_type == RelationType.DEPENDENCY.value:
            return base_style + 'dashed=1;dashPattern=5 5;endArrow=open;endFill=0;'
        elif rel_type == RelationType.USE.value:
            return base_style + 'dashed=1;dashPattern=5 5;endArrow=open;endFill=0;strokeColor=#666666;'
        elif rel_type == RelationType.COMPOSITION.value:
            return base_style + 'endArrow=diamond;endFill=1;'
        elif rel_type == RelationType.PUBLISH.value:
            return base_style + 'dashed=1;dashPattern=5 5;endArrow=classic;strokeColor=#d79b00;'
        elif rel_type == RelationType.FEED.value:
            return base_style + 'endArrow=classic;strokeColor=#82b366;'
        elif rel_type == RelationType.PROVIDES.value:
            return base_style + 'endArrow=circlePlus;endFill=0;strokeColor=#6c8ebf;'
        elif rel_type == RelationType.REQUIRES.value:
            return base_style + 'endArrow=halfCircle;endFill=0;strokeColor=#6c8ebf;'
        else:
            return base_style + 'endArrow=classic;'

    def _prettify(self, elem: ET.Element) -> str:
        """Return a pretty-printed XML string"""
        rough_string = ET.tostring(elem, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")


def generate_drawio(parsed_structure: Dict[str, Any], output_path: str):
    """Convenience function to generate Draw.io file"""
    generator = DrawioGenerator()
    generator.generate(parsed_structure, output_path)
