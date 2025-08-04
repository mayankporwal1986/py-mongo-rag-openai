import uuid
from typing import List
from datetime import datetime
from loguru import logger
from app.models.document_embedding import DocumentEmbedding, DocumentMetadata
from app.services.openai_service import openai_service
from app.services.text_chunker import text_chunker
from config.database import database


class EmbeddingService:
    async def process_document(self, content: str, filename: str, file_metadata: dict) -> str:
        """Process document: chunk, embed, and store"""
        try:
            document_id = str(uuid.uuid4())

            # Chunk the text
            chunks = await text_chunker.chunk_text(content, document_id)

            # Process chunks in batches
            batch_size = 20
            for i in range(0, len(chunks), batch_size):
                batch_chunks = chunks[i:i + batch_size]
                await self._process_chunk_batch(batch_chunks, document_id, filename, file_metadata)

            logger.info(f"Successfully processed document {filename} with {len(chunks)} chunks")
            return document_id

        except Exception as e:
            logger.error(f"Error processing document {filename}: {e}")
            raise

    async def _process_chunk_batch(self, chunks: List[tuple], document_id: str, filename: str, file_metadata: dict):
        """Process a batch of chunks"""
        try:
            # Extract text content for embedding
            texts = [chunk[0] for chunk in chunks]

            # Generate embeddings
            embeddings = await openai_service.generate_embeddings(texts)

            # Create document embedding objects
            documents = []
            for idx, ((content, start_pos, end_pos), embedding) in enumerate(zip(chunks, embeddings)):
                chunk_metadata = DocumentMetadata(
                    fileType=file_metadata.get('fileType', ''),
                    fileSize=file_metadata.get('fileSize', 0),
                    chunkSize=len(content),
                    pageNumber=file_metadata.get('pageNumber'),
                    startPosition=start_pos,
                    endPosition=end_pos
                )

                doc_embedding = DocumentEmbedding(
                    documentId=document_id,
                    fileName=filename,
                    content=content,
                    embedding=embedding,
                    chunkIndex=idx,
                    metadata=chunk_metadata,
                    createdAt=datetime.utcnow()
                )

                documents.append(doc_embedding.dict(by_alias=True))

            # Bulk insert to MongoDB
            if documents:
                result = await database.collection.insert_many(documents)
                logger.info(f"Inserted {len(result.inserted_ids)} chunk embeddings")

        except Exception as e:
            logger.error(f"Error processing chunk batch: {e}")
            raise


embedding_service = EmbeddingService()