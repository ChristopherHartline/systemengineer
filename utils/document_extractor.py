"""Text extraction from various document formats"""

from pathlib import Path
from typing import Optional
import logging


logger = logging.getLogger(__name__)


class DocumentExtractor:
    """Extract text from various document formats"""

    def __init__(self):
        """Initialize document extractor"""
        self.supported_formats = ['pdf', 'docx', 'md', 'txt']

    def extract_text(self, file_path: str) -> str:
        """
        Extract text from document

        Args:
            file_path: Path to document file

        Returns:
            Extracted text content

        Raises:
            ValueError: If file format is not supported
        """
        path = Path(file_path)
        extension = path.suffix.lower().lstrip('.')

        if extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {extension}")

        if extension == 'pdf':
            return self._extract_from_pdf(path)
        elif extension == 'docx':
            return self._extract_from_docx(path)
        elif extension in ['md', 'txt']:
            return self._extract_from_text(path)
        else:
            raise ValueError(f"Extraction not implemented for: {extension}")

    def _extract_from_pdf(self, path: Path) -> str:
        """
        Extract text from PDF file

        Args:
            path: Path to PDF file

        Returns:
            Extracted text
        """
        try:
            import PyPDF2

            text_content = []
            with open(path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                    except Exception as e:
                        logger.warning(f"Failed to extract page {page_num}: {e}")
                        continue

            extracted_text = '\n\n'.join(text_content)
            logger.info(f"Extracted {len(extracted_text)} characters from PDF")
            return extracted_text

        except ImportError:
            logger.error("PyPDF2 not installed. Install with: pip install PyPDF2")
            return self._create_placeholder_text(path, "PDF")
        except Exception as e:
            logger.error(f"Failed to extract PDF: {e}")
            return self._create_placeholder_text(path, "PDF")

    def _extract_from_docx(self, path: Path) -> str:
        """
        Extract text from DOCX file

        Args:
            path: Path to DOCX file

        Returns:
            Extracted text
        """
        try:
            import docx

            doc = docx.Document(path)
            text_content = []

            # Extract paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_content.append(paragraph.text)

            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        text_content.append(row_text)

            extracted_text = '\n\n'.join(text_content)
            logger.info(f"Extracted {len(extracted_text)} characters from DOCX")
            return extracted_text

        except ImportError:
            logger.error("python-docx not installed. Install with: pip install python-docx")
            return self._create_placeholder_text(path, "DOCX")
        except Exception as e:
            logger.error(f"Failed to extract DOCX: {e}")
            return self._create_placeholder_text(path, "DOCX")

    def _extract_from_text(self, path: Path) -> str:
        """
        Extract text from plain text/markdown file

        Args:
            path: Path to text file

        Returns:
            File content
        """
        try:
            with open(path, 'r', encoding='utf-8') as f:
                text = f.read()
            logger.info(f"Extracted {len(text)} characters from {path.suffix}")
            return text
        except Exception as e:
            logger.error(f"Failed to read text file: {e}")
            return self._create_placeholder_text(path, "TEXT")

    def _create_placeholder_text(self, path: Path, doc_type: str) -> str:
        """
        Create placeholder text when extraction fails

        Args:
            path: Path to document
            doc_type: Type of document

        Returns:
            Placeholder text
        """
        return f"""[EXTRACTION FAILED]

Document: {path.name}
Type: {doc_type}

Unable to extract text from this document.
Please ensure required libraries are installed or provide the content in a different format.

For {doc_type} support, install dependencies:
- PDF: pip install PyPDF2
- DOCX: pip install python-docx
"""


def extract_text_from_file(file_path: str) -> str:
    """
    Convenience function to extract text from file

    Args:
        file_path: Path to document

    Returns:
        Extracted text content
    """
    extractor = DocumentExtractor()
    return extractor.extract_text(file_path)


if __name__ == '__main__':
    # Test the extractor
    logging.basicConfig(level=logging.INFO)

    extractor = DocumentExtractor()
    print("Supported formats:", extractor.supported_formats)

    # Test with a text file
    test_file = Path("test.md")
    test_file.write_text("# Test Document\n\nThis is a test document for extraction.")

    text = extractor.extract_text(str(test_file))
    print(f"\nExtracted text:\n{text}")

    test_file.unlink()  # Clean up
