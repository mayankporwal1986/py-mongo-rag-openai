import pytest
from app.services.text_chunker import TextChunker


@pytest.mark.asyncio
async def test_text_chunker():
    """Test text chunking functionality"""
    chunker = TextChunker(chunk_size=100, overlap=20)

    text = "This is a test document. " * 50  # Create longer text
    chunks = await chunker.chunk_text(text, "test_doc_id")

    assert len(chunks) > 1
    assert all(len(chunk[0]) <= 120 for chunk in chunks)  # Allow for some overlap
    assert all(isinstance(chunk[1], int) and isinstance(chunk[2], int) for chunk in chunks)