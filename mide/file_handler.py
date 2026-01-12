"""File handling and processing for MIDE."""

import os
from typing import Optional, Tuple
from mide.config import Config


class FileHandler:
    """Handles file uploads and content extraction."""
    
    def __init__(self):
        """Initialize file handler."""
        self.max_file_size = Config.MAX_FILE_SIZE
        self.allowed_extensions = Config.ALLOWED_EXTENSIONS
    
    def validate_file(self, file_path: str) -> Tuple[bool, Optional[str]]:
        """Validate if a file can be processed.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not os.path.exists(file_path):
            return False, "File does not exist"
        
        # Check file size
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            return False, f"File size ({file_size} bytes) exceeds maximum ({self.max_file_size} bytes)"
        
        # Check file extension
        _, ext = os.path.splitext(file_path)
        if ext.lower() not in self.allowed_extensions:
            return False, f"File type {ext} is not supported. Allowed: {', '.join(self.allowed_extensions)}"
        
        return True, None
    
    def extract_text(self, file_path: str) -> str:
        """Extract text content from a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text content
        """
        is_valid, error = self.validate_file(file_path)
        if not is_valid:
            raise ValueError(error)
        
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        
        if ext == ".pdf":
            return self._extract_from_pdf(file_path)
        elif ext in {".txt", ".md", ".py", ".js", ".json", ".csv", ".xml", ".html"}:
            return self._extract_from_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def _extract_from_text(self, file_path: str) -> str:
        """Extract text from a text-based file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File content as string
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                raise ValueError(f"Could not read file: {e}")
        except Exception as e:
            raise ValueError(f"Error reading file: {e}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from a PDF file.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        try:
            # Try pdfplumber first (better for tables)
            try:
                import pdfplumber
                text_content = []
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            text_content.append(text)
                return "\n\n".join(text_content)
            except ImportError:
                # Fallback to PyPDF2
                try:
                    import PyPDF2
                    text_content = []
                    with open(file_path, 'rb') as f:
                        pdf_reader = PyPDF2.PdfReader(f)
                        for page in pdf_reader.pages:
                            text = page.extract_text()
                            if text:
                                text_content.append(text)
                    return "\n\n".join(text_content)
                except ImportError:
                    raise ImportError(
                        "PDF processing requires either 'pdfplumber' or 'PyPDF2'. "
                        "Install with: pip install pdfplumber or pip install PyPDF2"
                    )
        except Exception as e:
            raise ValueError(f"Error extracting text from PDF: {e}")
    
    def process_file_for_context(self, file_path: str, file_name: Optional[str] = None) -> str:
        """Process a file and format it for inclusion in conversation context.
        
        Args:
            file_path: Path to the file
            file_name: Optional custom name for the file
            
        Returns:
            Formatted text ready for context
        """
        file_name = file_name or os.path.basename(file_path)
        text_content = self.extract_text(file_path)
        
        # Format as a context message
        formatted = f"--- File: {file_name} ---\n{text_content}\n--- End of File ---"
        return formatted


