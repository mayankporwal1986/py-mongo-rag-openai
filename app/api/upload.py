import os
import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException
from loguru import logger
from app.utils.validators import file_validator
from app.services.document_extractor import document_extractor
from app.services.embedding_service import embedding_service

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process document"""
    temp_file_path = None

    try:
        # Validate file
        is_valid, message = await file_validator.validate_file(file)
        if not is_valid:
            raise HTTPException(status_code=400, detail=message)

        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            temp_file_path = temp_file.name
            content = await file.read()
            temp_file.write(content)

        # Validate MIME type
        is_valid_mime, mime_result = file_validator.validate_mime_type(temp_file_path)
        if not is_valid_mime:
            raise HTTPException(status_code=400, detail=mime_result)

        # Extract content
        text_content, metadata = await document_extractor.extract_content(temp_file_path, file.filename)

        if not text_content.strip():
            raise HTTPException(status_code=400, detail="No text content found in document")

        # Process document (chunk, embed, store)
        document_id = await embedding_service.process_document(text_content, file.filename, metadata)

        return {
            "message": "Document processed successfully",
            "documentId": document_id,
            "fileName": file.filename,
            "fileSize": metadata.get('fileSize', 0),
            "contentLength": len(text_content),
            "metadata": metadata
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

    finally:
        # Clean up temporary file
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)