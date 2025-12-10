from typing import Dict, Any, List, Tuple
import re


class RequirementValidator:
    """Utility class for validating requirements"""

    @staticmethod
    def validate_smart_criteria(requirement: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate if a requirement meets SMART criteria
        Returns (is_valid, list_of_issues)
        """
        issues = []

        # Check if requirement has required fields
        if not requirement.get("description"):
            issues.append("Missing description")

        description = requirement.get("description", "")

        # Specific: Check if requirement is specific enough (length and detail)
        if len(description) < 20:
            issues.append("Requirement is too vague or not specific enough")

        # Measurable: Check for quantifiable metrics or criteria
        measurable_keywords = [
            "shall",
            "must",
            "will",
            "should",
            "within",
            "at least",
            "no more than",
            "percentage",
            "number",
            "time",
            "speed",
        ]
        if not any(keyword in description.lower() for keyword in measurable_keywords):
            issues.append("Requirement lacks measurable criteria")

        # Achievable: Check for unrealistic terms
        unrealistic_keywords = [
            "perfect",
            "always",
            "never",
            "unlimited",
            "infinite",
            "instantaneous",
        ]
        if any(keyword in description.lower() for keyword in unrealistic_keywords):
            issues.append("Requirement may contain unrealistic expectations")

        # Relevant: Check if priority is set
        if not requirement.get("priority"):
            issues.append("Missing priority assignment")

        # Time-bound: Check for temporal constraints
        temporal_keywords = ["within", "by", "after", "before", "during", "deadline"]
        has_temporal = any(
            keyword in description.lower() for keyword in temporal_keywords
        )
        if not has_temporal and requirement.get("type") == "performance":
            issues.append("Performance requirement should specify time constraints")

        return len(issues) == 0, issues

    @staticmethod
    def check_ambiguity(requirement: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Check for ambiguous terms in requirements
        Returns (is_clear, list_of_ambiguous_terms)
        """
        ambiguous_terms = [
            "easy",
            "fast",
            "slow",
            "quick",
            "user-friendly",
            "efficient",
            "flexible",
            "robust",
            "scalable",
            "secure",
            "reliable",
            "high",
            "low",
            "good",
            "bad",
            "normal",
            "reasonable",
            "adequate",
            "appropriate",
        ]

        description = requirement.get("description", "").lower()
        found_terms = [term for term in ambiguous_terms if term in description]

        return len(found_terms) == 0, found_terms

    @staticmethod
    def validate_traceability(requirement: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate requirement traceability
        Returns (has_traceability, list_of_issues)
        """
        issues = []

        # Check for ID
        if not requirement.get("id"):
            issues.append("Missing requirement ID")

        # Check for verification method
        if not requirement.get("verification_method"):
            issues.append("Missing verification method")

        # Check for rationale
        if not requirement.get("rationale"):
            issues.append("Missing rationale (why this requirement exists)")

        return len(issues) == 0, issues


class ArchitectureValidator:
    """Utility class for validating architecture"""

    @staticmethod
    def validate_block_structure(block: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate block definition structure
        Returns (is_valid, list_of_issues)
        """
        issues = []

        # Check required fields
        if not block.get("id"):
            issues.append("Missing block ID")
        if not block.get("name"):
            issues.append("Missing block name")

        # Check naming conventions
        name = block.get("name", "")
        if name and not re.match(r"^[A-Z][a-zA-Z0-9_]*$", name):
            issues.append(
                "Block name should follow PascalCase convention (e.g., MyBlock)"
            )

        # Check for circular dependencies
        parent = block.get("parent_block")
        children = block.get("child_blocks", [])
        if parent and parent in children:
            issues.append("Circular dependency detected (parent in children)")

        return len(issues) == 0, issues

    @staticmethod
    def check_interface_consistency(
        blocks: List[Dict[str, Any]], interfaces: List[Dict[str, Any]]
    ) -> Tuple[bool, List[str]]:
        """
        Check if interfaces are consistent with blocks
        Returns (is_consistent, list_of_issues)
        """
        issues = []
        block_ids = {block.get("id") for block in blocks}

        for interface in interfaces:
            provider = interface.get("provider")
            consumer = interface.get("consumer")

            if provider and provider not in block_ids:
                issues.append(f"Interface provider '{provider}' not found in blocks")

            if consumer and consumer not in block_ids:
                issues.append(f"Interface consumer '{consumer}' not found in blocks")

        return len(issues) == 0, issues

    @staticmethod
    def validate_requirements_allocation(
        requirements: List[Dict[str, Any]],
        blocks: List[Dict[str, Any]],
        allocation: Dict[str, List[str]],
    ) -> Tuple[bool, List[str]]:
        """
        Validate that requirements are properly allocated to blocks
        Returns (is_complete, list_of_issues)
        """
        issues = []

        requirement_ids = {req.get("id") for req in requirements}
        block_ids = {block.get("id") for block in blocks}

        # Check all requirements are allocated
        allocated_reqs = set(allocation.keys())
        unallocated = requirement_ids - allocated_reqs

        if unallocated:
            issues.append(f"Unallocated requirements: {', '.join(unallocated)}")

        # Check allocated blocks exist
        for req_id, allocated_blocks in allocation.items():
            for block_id in allocated_blocks:
                if block_id not in block_ids:
                    issues.append(
                        f"Requirement {req_id} allocated to non-existent block {block_id}"
                    )

        return len(issues) == 0, issues


class DiagramValidator:
    """Utility class for validating diagrams"""

    @staticmethod
    def validate_plantuml_syntax(plantuml_code: str) -> Tuple[bool, List[str]]:
        """
        Basic validation of PlantUML syntax
        Returns (is_valid, list_of_issues)
        """
        issues = []

        # Check for start and end tags
        if "@startuml" not in plantuml_code:
            issues.append("Missing @startuml tag")
        if "@enduml" not in plantuml_code:
            issues.append("Missing @enduml tag")

        # Check for balanced braces
        open_braces = plantuml_code.count("{")
        close_braces = plantuml_code.count("}")
        if open_braces != close_braces:
            issues.append(
                f"Unbalanced braces: {open_braces} open, {close_braces} close"
            )

        # Check for balanced parentheses
        open_parens = plantuml_code.count("(")
        close_parens = plantuml_code.count(")")
        if open_parens != close_parens:
            issues.append(
                f"Unbalanced parentheses: {open_parens} open, {close_parens} close"
            )

        return len(issues) == 0, issues

    @staticmethod
    def validate_sysml_stereotypes(plantuml_code: str) -> Tuple[bool, List[str]]:
        """
        Validate SysML stereotypes usage
        Returns (is_valid, list_of_issues)
        """
        valid_stereotypes = [
            "block",
            "requirement",
            "testCase",
            "valueType",
            "flowSpecification",
            "constraint",
            "problem",
            "rationale",
        ]

        issues = []

        # Find all stereotypes in the code
        stereotype_pattern = r"<<(\w+)>>"
        found_stereotypes = re.findall(stereotype_pattern, plantuml_code)

        # Check if stereotypes are valid
        for stereotype in found_stereotypes:
            if stereotype not in valid_stereotypes:
                issues.append(f"Invalid or non-standard SysML stereotype: <<{stereotype}>>")

        return len(issues) == 0, issues
