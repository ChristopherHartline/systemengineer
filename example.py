#!/usr/bin/env python3
"""
Example script demonstrating the system engineering workflow
"""

import asyncio
import logging
from workflows import create_workflow

# Configure logging
logging.basicConfig(level=logging.INFO)


async def simple_example():
    """Simple example: Design a temperature monitoring system"""
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Temperature Monitoring System")
    print("=" * 80 + "\n")

    workflow = create_workflow()

    user_input = """
    Design a temperature monitoring system with the following requirements:
    - Monitor temperature from 10 sensors distributed across a building
    - Alert operators when temperature exceeds 30°C or drops below 15°C
    - Store historical temperature data for 1 year
    - Display real-time dashboard showing all sensor readings
    - Generate daily and monthly reports
    - System must respond to alerts within 1 second
    - System shall maintain 99.9% uptime
    """

    final_state = await workflow.run(user_input)

    print(f"\n✅ Workflow completed!")
    print(f"📋 Requirements extracted: {len(final_state.current_requirements)}")
    print(f"🏗️  Blocks designed: {len(final_state.context.get('blocks', []))}")
    print(f"📊 Diagrams generated: {len(final_state.diagrams)}")

    if final_state.validation_results:
        validation = final_state.validation_results[-1]
        score = validation.get("validation_summary", {}).get("score", 0)
        print(f"✓ Validation score: {score}/100")


async def requirements_only_example():
    """Example: Just extract and analyze requirements"""
    print("\n" + "=" * 80)
    print("EXAMPLE 2: Requirements Analysis Only")
    print("=" * 80 + "\n")

    workflow = create_workflow()

    user_input = """
    Analyze these requirements for a smart home system:
    - Control lights, thermostat, and security system remotely
    - Voice control integration
    - Mobile app for iOS and Android
    - Energy usage monitoring and optimization
    - Integration with existing home automation protocols
    - Secure encrypted communication
    """

    final_state = await workflow.run(user_input)

    print(f"\n📋 Requirements Analysis:")
    for req in final_state.current_requirements[:5]:
        print(f"  • {req.get('id')}: {req.get('name')}")
        print(f"    Priority: {req.get('priority')} | Type: {req.get('requirement_type')}")

    if final_state.context.get("requirements_analysis"):
        analysis = final_state.context["requirements_analysis"]
        print(f"\n📊 Analysis Summary:")
        print(f"  Completeness: {analysis.get('completeness', 'N/A')}")
        if analysis.get("gaps"):
            print(f"  Gaps identified: {len(analysis['gaps'])}")
        if analysis.get("conflicts"):
            print(f"  Conflicts found: {len(analysis['conflicts'])}")


async def architecture_example():
    """Example: Design architecture from requirements"""
    print("\n" + "=" * 80)
    print("EXAMPLE 3: Architecture Design")
    print("=" * 80 + "\n")

    workflow = create_workflow()

    # This would typically follow requirements elicitation
    # For this example, we'll use a direct request
    user_input = """
    Design the architecture for an IoT sensor network system:

    Requirements:
    - Collect data from 1000+ IoT sensors
    - Process data in real-time
    - Store data for analytics
    - Provide REST API for external systems
    - Support horizontal scaling
    - Handle sensor failures gracefully
    """

    final_state = await workflow.run(user_input)

    if final_state.context.get("architecture"):
        arch = final_state.context["architecture"]
        print(f"\n🏗️  System Architecture: {arch.get('system_name')}")
        print(f"Description: {arch.get('description')}")

        blocks = arch.get("blocks", [])
        print(f"\nComponents ({len(blocks)}):")
        for block in blocks[:5]:
            print(f"  • {block.get('name')}: {block.get('description', 'N/A')[:60]}...")


async def validation_example():
    """Example: Validate a design"""
    print("\n" + "=" * 80)
    print("EXAMPLE 4: Design Validation")
    print("=" * 80 + "\n")

    workflow = create_workflow()

    user_input = """
    Design and validate a web application with these requirements:
    - User authentication and authorization
    - RESTful API
    - Database for user data
    - Fast response times
    - Secure communication
    """

    final_state = await workflow.run(user_input)

    if final_state.validation_results:
        validation = final_state.validation_results[-1]

        print(f"\n✓ Validation Results:")

        summary = validation.get("validation_summary", {})
        print(f"  Overall Status: {summary.get('overall_status', 'unknown').upper()}")
        print(f"  Score: {summary.get('score', 0)}/100")

        req_val = validation.get("requirements_validation", {})
        issues = req_val.get("issues", [])
        if issues:
            print(f"\n  Issues Found ({len(issues)}):")
            for issue in issues[:3]:
                print(f"    • [{issue.get('severity')}] {issue.get('description')}")
                print(f"      → {issue.get('recommendation')}")

        recommendations = validation.get("recommendations", [])
        if recommendations:
            print(f"\n  Recommendations ({len(recommendations)}):")
            for rec in recommendations[:3]:
                print(f"    • [{rec.get('priority')}] {rec.get('recommendation')}")


async def main():
    """Run all examples"""
    print("\n" + "=" * 80)
    print("SYSTEM ENGINEERING WORKFLOW - EXAMPLES")
    print("=" * 80)

    try:
        # Run examples
        await simple_example()
        await asyncio.sleep(1)

        await requirements_only_example()
        await asyncio.sleep(1)

        await architecture_example()
        await asyncio.sleep(1)

        await validation_example()

        print("\n" + "=" * 80)
        print("✨ All examples completed!")
        print("=" * 80 + "\n")

    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
