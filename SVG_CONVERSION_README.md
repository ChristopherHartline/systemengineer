# SVG to Draw.io/PlantUML Conversion Feature

## Overview

This feature extends the System Engineering Workflow to support converting SVG diagrams (especially UML/SysML component diagrams) into editable formats:
- **Draw.io** (.drawio) - for visual editing
- **PlantUML** (.puml) - for text-based diagram management

## Workflow Modes

### Mode A: Text → SysML/PlantUML (Original)
Use the existing system to generate diagrams from text descriptions:
```bash
python3 main.py cli "Design a temperature monitoring system"
```

### Mode B: SVG → Draw.io + PlantUML (New)
Convert existing SVG diagrams to editable formats:
```bash
python3 main.py convert diagram.svg
```

## Use Cases

### Primary Workflow (Recommended)
1. **Create with Claude.ai**: Use Claude.ai to generate detailed SVG diagrams
2. **Convert**: Use this tool to convert SVG → Draw.io + PlantUML
3. **Edit**: Open in Draw.io or use PlantUML for further refinement

### Direct Workflow
1. **Describe**: Provide text description of your system
2. **Generate**: Tool creates SysML diagrams via PlantUML

## Installation

The SVG conversion feature requires no additional dependencies beyond the base project requirements:
- Python 3.8+
- Standard library only (xml.etree, pathlib, json)

## Usage

### Quick Start

```bash
# Convert your SVG diagram
python3 test_svg_conversion.py

# This will process uml_component_diagram.svg and create:
# - storage/diagrams/uml_component_diagram.drawio
# - storage/diagrams/uml_component_diagram.puml
# - storage/diagrams/uml_component_diagram_structure.json
```

### Using main.py

```bash
# Convert SVG with all options
python3 main.py convert diagram.svg \
  --output ./my_output \
  --save-structure

# Convert to Draw.io only
python3 main.py convert diagram.svg --drawio-only

# Convert to PlantUML only
python3 main.py convert diagram.svg --plantuml-only
```

### Using standalone converter

```bash
# Basic conversion
python3 convert_svg.py diagram.svg

# With custom output directory
python3 convert_svg.py diagram.svg --output ./output

# Save intermediate structure
python3 convert_svg.py diagram.svg --save-structure
```

## Architecture

### Components

#### 1. SVG Parser (`utils/svg_parser.py`)
Extracts diagram structure from SVG:
- Components (with stereotypes, operations, attributes)
- Layers/Packages
- Relationships (dependencies, associations, etc.)

```python
from utils.svg_parser import parse_svg

structure = parse_svg("diagram.svg")
# Returns: {
#   'title': str,
#   'components': List[Component],
#   'layers': List[Layer],
#   'relationships': List[Relationship]
# }
```

#### 2. Draw.io Generator (`utils/drawio_generator.py`)
Creates Draw.io XML format:
- Preserves visual hierarchy with swimlanes
- Maintains color coding
- Supports component stereotypes
- Includes operations and attributes

```python
from utils.drawio_generator import generate_drawio

generate_drawio(parsed_structure, "output.drawio")
```

#### 3. PlantUML Generator (`utils/plantuml_generator.py`)
Generates PlantUML SysML code:
- Package/layer organization
- Component definitions with stereotypes
- Relationships with proper notation
- SysML-compliant syntax

```python
from utils.plantuml_generator import generate_plantuml

plantuml_code = generate_plantuml(parsed_structure, "output.puml")
```

#### 4. SVG Converter Agent (`agents/svg_converter.py`)
Integrates conversion into the workflow system:
- State management
- Batch processing
- Error handling
- Results tracking

### Supported Diagram Elements

#### Components
- External systems (`<<external>>`)
- Subsystems (`<<subsystem>>`)
- Components (`<<component>>`)
- Interfaces (`<<interface>>`)
- Middleware (`<<middleware>>`)
- Utilities (`<<utility>>`)

#### Relationships
- Dependency (dashed arrow)
- Use (dashed arrow)
- Composition (diamond)
- Association (solid arrow)
- Provides interface (lollipop)
- Requires interface (socket)
- Publish/Subscribe
- Data flow

#### Layers/Packages
- Automatic detection from SVG groups
- Color-coded by type:
  - External/Hardware: Orange
  - Middleware: Blue
  - Core/Fusion: Green
  - Support: Gray
  - Output: Red
  - Configuration: Yellow

## Output Formats

### Draw.io (.drawio)
- Fully editable in Draw.io/diagrams.net
- Preserves colors and layout
- Components as rounded rectangles
- Relationships as connectors
- Layers as swimlanes

**Opening in Draw.io:**
1. Go to https://app.diagrams.net
2. File → Open → Select your .drawio file
3. Edit and export as needed

### PlantUML (.puml)
- Text-based diagram format
- Version control friendly
- Renders to PNG/SVG/PDF
- SysML notation compliant

**Rendering PlantUML:**
```bash
# Using PlantUML server
# Visit: http://www.plantuml.com/plantuml/uml/

# Or install locally:
brew install plantuml  # macOS
apt-get install plantuml  # Linux

# Render:
plantuml output.puml
```

### Structure JSON (.json)
Raw extracted structure for custom processing:
```json
{
  "title": "System Diagram",
  "components": [...],
  "layers": [...],
  "relationships": [...]
}
```

## Example: FALCON TOSA Diagram

The included `uml_component_diagram.svg` demonstrates a complex aerospace navigation system:

**Parsed Statistics:**
- Title: FALCON TOSA: UML Component Diagram
- Components: 23
- Layers: 7 (Hardware, Middleware, Abstraction, Core, Output, Support, Configuration)
- Relationships: Multiple dependencies and data flows

**Generated Outputs:**
1. **Draw.io**: Editable component diagram with swimlanes
2. **PlantUML**: 170+ lines of SysML code with:
   - Package organization
   - Component stereotypes
   - Operations and attributes
   - Relationships

## Troubleshooting

### Common Issues

**Issue: XML Parse Error**
```
ParseError: not well-formed (invalid token)
```
**Solution**: The SVG may contain unescaped special characters. The parser automatically handles:
- Unicode quotes (`«`, `»`)
- Ampersands (`&`)
- Other XML entities

**Issue: No Components Found**
```
Components: 0
```
**Solution**: Ensure your SVG uses standard UML notation with:
- `<rect>` elements for components
- `<text>` elements for labels
- `<g>` groups with IDs

**Issue: Missing Relationships**
```
Relationships: 0
```
**Solution**: Relationship extraction requires:
- `<path>` elements for connections
- Nearby `<text>` labels
- Standard arrow markers

### Limitations

1. **Relationship Detection**: Currently simplified - complex path geometries may not be fully parsed
2. **SVG Variants**: Optimized for component diagrams generated by drawing tools
3. **Layout**: Draw.io output uses approximate positioning - manual adjustment may be needed
4. **Stereotypes**: Limited to UML/SysML standard stereotypes

## Extending the Feature

### Adding New Diagram Types

Edit `utils/svg_parser.py` to support additional stereotypes:

```python
class ComponentType(Enum):
    COMPONENT = "component"
    YOUR_TYPE = "your_type"  # Add here
```

### Custom Output Formats

Create a new generator in `utils/`:

```python
def generate_custom(parsed_structure: Dict[str, Any], output_path: str):
    """Generate custom format from parsed structure"""
    # Your implementation here
    pass
```

### Improving Relationship Detection

The relationship detection in `_extract_relationships()` can be enhanced with:
- SVG path parsing libraries
- Geometric intersection algorithms
- Machine learning for pattern recognition

## Integration with Existing Workflow

The SVG converter integrates with the existing agent system:

```python
from agents import SVGConverterAgent
from models.base import AgentState

agent = SVGConverterAgent()
state = AgentState(workflow_id="test")
state.context['svg_path'] = "diagram.svg"

new_state = await agent.process(state)
# Results in state.diagrams and state.context['conversions']
```

## Future Enhancements

- [ ] API endpoint for SVG upload
- [ ] Web UI for drag-and-drop conversion
- [ ] Batch processing multiple SVGs
- [ ] XMI export for MagicDraw/Enterprise Architect
- [ ] Improved relationship extraction with ML
- [ ] Support for sequence diagrams, state machines
- [ ] Bidirectional sync (Draw.io ↔ PlantUML)
- [ ] Integration with requirements traceability

## Contributing

To contribute to the SVG conversion feature:

1. **Add test cases** in `test_svg_conversion.py`
2. **Update parsers** for new diagram types
3. **Enhance generators** for better output quality
4. **Document** new features in this README

## License

MIT License - Same as main project

## Support

For issues specific to SVG conversion:
- Check this README first
- Review example: `uml_component_diagram.svg`
- Inspect generated JSON structure
- Open GitHub issue with SVG sample

---

**Related Documentation:**
- [Main README](README.md) - Overall project documentation
- [Installation Guide](INSTALLATION.md) - Setup instructions
- [Quick Start](QUICKSTART.md) - Getting started guide
