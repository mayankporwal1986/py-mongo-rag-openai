import os
import magic
from pathlib import Path
from typing import Tuple, Dict, Any
import PyPDF2
import pdfplumber
from docx import Document
from loguru import logger


class DocumentExtractor:
    def __init__(self):
        self.supported_types = {
            'application/pdf': self._extract_pdf,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._extract_docx,
            'application/msword': self._extract_doc,
            'text/plain': self._extract_txt
        }

    async def extract_content(self, file_path: str, filename: str) -> Tuple[str, Dict[str, Any]]:
        """Extract content and metadata from document"""
        try:
            # Detect MIME type
            mime_type = magic.from_file(file_path, mime=True)

            if mime_type not in self.supported_types:
                raise ValueError(f"Unsupported file type: {mime_type}")

            # Extract content using appropriate method
            content, metadata = await self.supported_types[mime_type](file_path)

            # Add common metadata
            file_stats = os.stat(file_path)
            metadata.update({
                'fileName': filename,
                'fileType': Path(filename).suffix.lower(),
                'fileSize': file_stats.st_size,
                'mimeType': mime_type
            })

            logger.info(f"Extracted content from {filename}: {len(content)} characters")
            return content, metadata

        except Exception as e:
            logger.error(f"Error extracting content from {filename}: {e}")
            raise

    async def _extract_pdf(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract content from PDF file"""
        content = ""
        metadata = {"pageCount": 0}

        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata["pageCount"] = len(pdf_reader.pages)

                for page_num, page in enumerate(pdf_reader.pages):
                    content += f"\n[Page {page_num + 1}]\n"
                    content += page.extract_text()

        except Exception:
            # Fallback to pdfplumber for complex PDFs
            with pdfplumber.open(file_path) as pdf:
                metadata["pageCount"] = len(pdf.pages)
                for page_num, page in enumerate(pdf.pages):
                    content += f"\n[Page {page_num + 1}]\n"
                    content += page.extract_text() or ""

        return content.strip(), metadata

    async def _extract_docx(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract content from DOCX file"""
        doc = Document(file_path)
        content = ""
        metadata = {"paragraphCount": len(doc.paragraphs)}

        for paragraph in doc.paragraphs:
            content += paragraph.text + "\n"

        return content.strip(), metadata

    async def _extract_doc(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract content from DOC file (legacy format)"""
        # For simplicity, treating as docx - in production, use python-docx2txt or similar
        return await self._extract_docx(file_path)

    async def _extract_txt(self, file_path: str) -> Tuple[str, Dict[str, Any]]:
        """Extract content from TXT file"""
        encodings = ['utf-8', 'latin-1', 'cp1252']
        content = ""

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    content = file.read()
                break
            except UnicodeDecodeError:
                continue

        if not content:
            raise ValueError("Could not decode text file with supported encodings")

        metadata = {"encoding": encoding, "lineCount": content.count('\n')}
        return content, metadata


document_extractor = DocumentExtractor()