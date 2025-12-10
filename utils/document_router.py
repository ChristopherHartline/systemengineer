"""Document processing router with regex-based logic"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from enum import Enum
import logging


logger = logging.getLogger(__name__)


class DocumentType(Enum):
    """Supported document types"""
    SVG = "svg"
    PDF = "pdf"
    DOCX = "docx"
    MARKDOWN = "md"
    TEXT = "txt"
    UNKNOWN = "unknown"


class ProcessingAction(Enum):
    """Actions to take based on document and request"""
    CONVERT_SVG_TO_DRAWIO = "convert_svg_to_drawio"
    CONVERT_SVG_TO_PLANTUML = "convert_svg_to_plantuml"
    CONVERT_SVG_TO_BOTH = "convert_svg_to_both"
    EXTRACT_TEXT_TO_PLANTUML = "extract_text_to_plantuml"
    TEXT_TO_PLANTUML = "text_to_plantuml"
    UNKNOWN = "unknown"


class DocumentRouter:
    """Routes documents to appropriate processing pipeline"""

    # Regex patterns for intent detection
    PATTERNS = {
        'drawio': re.compile(r'\b(draw\.?io|drawio)\b', re.IGNORECASE),
        'plantuml': re.compile(r'\b(plant\s?uml|plantuml|puml|\.puml)\b', re.IGNORECASE),
        'uml': re.compile(r'\b(uml|unified\s+modeling\s+language)\b', re.IGNORECASE),
        'sysml': re.compile(r'\b(sysml|systems?\s+modeling\s+language)\b', re.IGNORECASE),
        'diagram': re.compile(r'\b(diagram|chart|visualization|visualize)\b', re.IGNORECASE),
        'convert': re.compile(r'\b(convert|transform|translate|change)\b', re.IGNORECASE),
        'both': re.compile(r'\b(both|all|everything)\b', re.IGNORECASE),
        'dodaf': re.compile(r'\b(ov-?\d+|sv-?\d+|dodaf|operational\s+view|system\s+view)\b', re.IGNORECASE),
        'create': re.compile(r'\b(create|generate|design|build|develop)\b', re.IGNORECASE),
    }

    def __init__(self):
        """Initialize document router"""
        pass

    def detect_document_type(self, file_path: str) -> DocumentType:
        """
        Detect document type from file extension

        Args:
            file_path: Path to document

        Returns:
            DocumentType enum
        """
        path = Path(file_path)
        extension = path.suffix.lower().lstrip('.')

        try:
            return DocumentType(extension)
        except ValueError:
            logger.warning(f"Unknown document type: {extension}")
            return DocumentType.UNKNOWN

    def analyze_request(self, user_request: str) -> Dict[str, bool]:
        """
        Analyze user request for intent keywords

        Args:
            user_request: User's text request

        Returns:
            Dictionary of detected intents
        """
        intents = {}
        for intent, pattern in self.PATTERNS.items():
            intents[intent] = bool(pattern.search(user_request))

        logger.info(f"Detected intents: {[k for k, v in intents.items() if v]}")
        return intents

    def route_document(
        self,
        file_path: Optional[str],
        user_request: str
    ) -> Tuple[ProcessingAction, Dict[str, any]]:
        """
        Route document to appropriate processing action

        Args:
            file_path: Path to uploaded file (None if text-only)
            user_request: User's text request

        Returns:
            Tuple of (ProcessingAction, metadata dict)
        """
        metadata = {
            'file_path': file_path,
            'user_request': user_request,
            'intents': self.analyze_request(user_request)
        }

        # Case 1: No file provided - text-based generation
        if not file_path:
            # Check for diagram generation intent (UML, SysML, DoDAF, or generic "create/design")
            intents = metadata['intents']
            wants_diagram = (intents['uml'] or intents['sysml'] or
                           intents['diagram'] or intents['dodaf'] or
                           intents['create'])

            if wants_diagram:
                logger.info("Route: Text → PlantUML generation")
                return ProcessingAction.TEXT_TO_PLANTUML, metadata
            else:
                logger.warning("No file and unclear intent")
                return ProcessingAction.UNKNOWN, metadata

        # Case 2: File provided
        doc_type = self.detect_document_type(file_path)
        metadata['document_type'] = doc_type

        # SVG file handling
        if doc_type == DocumentType.SVG:
            return self._route_svg(metadata)

        # Document file handling (PDF, DOCX, MD)
        elif doc_type in [DocumentType.PDF, DocumentType.DOCX, DocumentType.MARKDOWN]:
            return self._route_document_file(metadata)

        # Unknown file type
        else:
            logger.error(f"Unsupported document type: {doc_type}")
            return ProcessingAction.UNKNOWN, metadata

    def _route_svg(self, metadata: Dict) -> Tuple[ProcessingAction, Dict]:
        """
        Route SVG file based on user request

        Args:
            metadata: Request metadata

        Returns:
            Tuple of (ProcessingAction, metadata)
        """
        intents = metadata['intents']

        # Check for specific format requests
        wants_drawio = intents['drawio']
        wants_plantuml = intents['plantuml'] or intents['uml'] or intents['sysml']
        wants_both = intents['both']

        # Determine action
        if wants_both or (wants_drawio and wants_plantuml):
            logger.info("Route: SVG → Both Draw.io and PlantUML")
            return ProcessingAction.CONVERT_SVG_TO_BOTH, metadata

        elif wants_drawio:
            logger.info("Route: SVG → Draw.io only")
            return ProcessingAction.CONVERT_SVG_TO_DRAWIO, metadata

        elif wants_plantuml:
            logger.info("Route: SVG → PlantUML only")
            return ProcessingAction.CONVERT_SVG_TO_PLANTUML, metadata

        # Default for SVG with "convert" or unclear intent
        elif intents['convert'] or intents['diagram']:
            logger.info("Route: SVG → Both (default for 'convert')")
            return ProcessingAction.CONVERT_SVG_TO_BOTH, metadata

        else:
            # User just uploaded SVG, provide both
            logger.info("Route: SVG → Both (default)")
            return ProcessingAction.CONVERT_SVG_TO_BOTH, metadata

    def _route_document_file(self, metadata: Dict) -> Tuple[ProcessingAction, Dict]:
        """
        Route document file (PDF, DOCX, MD) based on user request

        Args:
            metadata: Request metadata

        Returns:
            Tuple of (ProcessingAction, metadata)
        """
        intents = metadata['intents']

        # Check if user wants diagrams
        wants_diagram = intents['uml'] or intents['sysml'] or \
                       intents['diagram'] or intents['plantuml']

        if wants_diagram:
            logger.info(f"Route: {metadata['document_type'].value.upper()} → Extract text → PlantUML")
            return ProcessingAction.EXTRACT_TEXT_TO_PLANTUML, metadata
        else:
            # No clear intent, but they uploaded a doc
            logger.info(f"Route: {metadata['document_type'].value.upper()} → Extract text → PlantUML (default)")
            return ProcessingAction.EXTRACT_TEXT_TO_PLANTUML, metadata

    def get_output_formats(self, action: ProcessingAction) -> List[str]:
        """
        Get expected output formats for an action

        Args:
            action: ProcessingAction

        Returns:
            List of output format extensions
        """
        format_map = {
            ProcessingAction.CONVERT_SVG_TO_DRAWIO: ['drawio'],
            ProcessingAction.CONVERT_SVG_TO_PLANTUML: ['puml'],
            ProcessingAction.CONVERT_SVG_TO_BOTH: ['drawio', 'puml'],
            ProcessingAction.EXTRACT_TEXT_TO_PLANTUML: ['puml', 'png'],
            ProcessingAction.TEXT_TO_PLANTUML: ['puml', 'png'],
        }
        return format_map.get(action, [])


def route_user_input(
    file_path: Optional[str],
    user_request: str
) -> Tuple[ProcessingAction, Dict]:
    """
    Convenience function to route user input

    Args:
        file_path: Path to uploaded file (None if text-only)
        user_request: User's text request

    Returns:
        Tuple of (ProcessingAction, metadata dict)
    """
    router = DocumentRouter()
    return router.route_document(file_path, user_request)


if __name__ == '__main__':
    # Test the router
    logging.basicConfig(level=logging.INFO)

    router = DocumentRouter()

    # Test cases
    test_cases = [
        ("diagram.svg", "convert this to drawio"),
        ("diagram.svg", "give me plantuml"),
        ("diagram.svg", "convert this"),
        ("requirements.pdf", "create a UML diagram"),
        ("spec.docx", "generate SysML"),
        (None, "design a temperature monitoring system with UML"),
    ]

    print("Testing Document Router:\n")
    for file_path, request in test_cases:
        action, metadata = router.route_document(file_path, request)
        formats = router.get_output_formats(action)
        print(f"Input: {file_path or 'TEXT'} + '{request}'")
        print(f"  → Action: {action.value}")
        print(f"  → Outputs: {formats}")
        print()
