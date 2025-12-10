"""
Test script for OV-1 diagram generation
"""

from agents.dodaf_generator import DoDAFGenerator
from pathlib import Path

def test_ov1_generation():
    """Test OV-1 diagram generation"""
    print("=" * 60)
    print("Testing OV-1 Diagram Generation")
    print("=" * 60)

    # Initialize generator
    generator = DoDAFGenerator()

    # Test system description
    system_description = """
    Design a temperature monitoring system for industrial facilities.

    The system includes:
    - Warehouse operators who monitor temperature readings
    - Maintenance personnel who respond to alerts
    - Field technicians who service sensors
    - Integration with external HVAC control systems
    - Connection to cloud analytics platform
    - Real-time monitoring capability
    - Automated alert generation when thresholds exceeded
    - Historical data storage and reporting
    - Mobile access for remote monitoring
    """

    stakeholders = [
        "Facility Manager",
        "Operations Director",
        "IT Administrator"
    ]

    print("\n📝 System Description:")
    print(system_description[:200] + "...")

    print("\n👥 Stakeholders:")
    for s in stakeholders:
        print(f"  - {s}")

    # Generate OV-1
    print("\n🔧 Generating OV-1 diagram...")
    result = generator.generate_ov1(
        system_description=system_description,
        stakeholders=stakeholders,
        context="Industrial Temperature Monitoring System"
    )

    # Display results
    print("\n✅ Generation Complete!")
    print(f"\n📊 View Type: {result['view_type']}")
    print(f"📋 View Name: {result['view_name']}")

    print(f"\n🔍 Extracted Elements:")
    print(f"  - Actors: {len(result['elements']['actors'])}")
    for actor in result['elements']['actors'][:3]:
        print(f"    • {actor}")

    print(f"  - Operational Nodes: {len(result['elements']['operational_nodes'])}")
    for node in result['elements']['operational_nodes'][:3]:
        print(f"    • {node}")

    print(f"  - External Systems: {len(result['elements']['external_systems'])}")
    for ext in result['elements']['external_systems'][:3]:
        print(f"    • {ext}")

    print(f"  - Capabilities: {len(result['elements']['capabilities'])}")
    for cap in result['elements']['capabilities'][:3]:
        print(f"    • {cap}")

    # Save PlantUML file
    output_dir = Path("./storage/test_output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "test_OV-1.puml"

    with open(output_file, 'w') as f:
        f.write(result['plantuml'])

    print(f"\n💾 Saved to: {output_file}")
    print(f"\n📏 PlantUML size: {len(result['plantuml'])} characters")

    # Show preview of PlantUML
    print("\n📄 PlantUML Preview (first 500 chars):")
    print("-" * 60)
    print(result['plantuml'][:500])
    print("...")
    print("-" * 60)

    # Test other views
    print("\n🔧 Testing OV-2 generation...")
    result_ov2 = generator.generate_ov2(system_description)
    print(f"✅ OV-2 generated: {result_ov2['view_name']}")

    print("\n🔧 Testing SV-1 generation...")
    result_sv1 = generator.generate_sv1(system_description)
    print(f"✅ SV-1 generated: {result_sv1['view_name']}")

    print("\n" + "=" * 60)
    print("🎉 All tests passed!")
    print("=" * 60)

    print("\n💡 Next Steps:")
    print("1. Open the .puml file in a PlantUML viewer")
    print("2. Or visit: http://www.plantuml.com/plantuml")
    print("3. Paste the PlantUML code to render the diagram")

    return result

if __name__ == "__main__":
    test_ov1_generation()
