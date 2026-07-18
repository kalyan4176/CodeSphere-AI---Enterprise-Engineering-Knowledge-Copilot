import io
from typing import List, Dict, Any
from pypdf import PdfReader
from app.core.logging import logger
from app.utils.chunker import python_ast_split, recursive_character_split


class ParserService:
    def parse_text(self, content: bytes) -> str:
        """Decode plain text bytes (txt, md, json, csv, etc.) into string."""
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError:
            try:
                return content.decode("latin-1")
            except Exception as e:
                logger.error(f"Failed to decode text file content: {str(e)}")
                raise

    def parse_pdf(self, content: bytes) -> str:
        """Extract text from PDF file bytes locally without external dependencies."""
        try:
            pdf_file = io.BytesIO(content)
            reader = PdfReader(pdf_file)
            text_parts = []
            
            for idx, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
                    
            return "\n\n".join(text_parts)
        except Exception as e:
            logger.error(f"Error parsing PDF document bytes: {str(e)}")
            raise

    def parse_code(self, content_str: str, file_extension: str) -> List[Dict[str, Any]]:
        """Parse source code based on language extensions and extract structural AST blocks."""
        ext = file_extension.lower().strip(".")
        
        if ext == "py":
            return python_ast_split(content_str)
        else:
            generic_chunks = recursive_character_split(content_str, chunk_size=1200, chunk_overlap=150)
            return [
                {
                    "content": chunk,
                    "metadata": {
                        "type": "code_block",
                        "language": ext
                    }
                }
                for chunk in generic_chunks
            ]
