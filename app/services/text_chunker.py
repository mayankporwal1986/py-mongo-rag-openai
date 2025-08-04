import re
from typing import List, Tuple
from loguru import logger
from config.settings import settings


class TextChunker:
    def __init__(self, chunk_size: int = None, overlap: int = None):
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.overlap = overlap or settings.CHUNK_OVERLAP

    async def chunk_text(self, text: str, document_id: str) -> List[Tuple[str, int, int]]:
        """Split text into semantic chunks with overlap"""
        try:
            # Clean text
            text = self._clean_text(text)

            # Split into sentences first
            sentences = self._split_into_sentences(text)

            chunks = []
            current_chunk = ""
            current_start = 0

            for sentence in sentences:
                # Check if adding this sentence would exceed chunk size
                if len(current_chunk) + len(sentence) > self.chunk_size and current_chunk:
                    # Save current chunk
                    end_pos = current_start + len(current_chunk)
                    chunks.append((current_chunk.strip(), current_start, end_pos))

                    # Start new chunk with overlap
                    overlap_text = self._get_overlap_text(current_chunk)
                    current_start = end_pos - len(overlap_text)
                    current_chunk = overlap_text + sentence
                else:
                    current_chunk += sentence
                    if not current_chunk.strip():
                        current_start = text.find(sentence, current_start)

            # Add the last chunk
            if current_chunk.strip():
                end_pos = current_start + len(current_chunk)
                chunks.append((current_chunk.strip(), current_start, end_pos))

            logger.info(f"Created {len(chunks)} chunks for document {document_id}")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking text: {e}")
            raise

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove excessive newlines
        text = re.sub(r'\n+', '\n', text)
        return text.strip()

    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences while preserving structure"""
        # Simple sentence splitting - can be enhanced with spaCy
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s + ' ' for s in sentences if s.strip()]

    def _get_overlap_text(self, chunk: str) -> str:
        """Get overlap text from the end of current chunk"""
        if len(chunk) <= self.overlap:
            return chunk

        # Try to find a natural break point (sentence end)
        overlap_start = len(chunk) - self.overlap
        sentence_ends = [m.start() for m in re.finditer(r'[.!?]\s+', chunk[overlap_start:])]

        if sentence_ends:
            overlap_start += sentence_ends[0] + 2

        return chunk[overlap_start:]


text_chunker = TextChunker()