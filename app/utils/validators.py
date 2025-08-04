import os
import magic
from pathlib import Path
from typing import Tuple
from fastapi import UploadFile, HTTPException
from config.settings import settings


class FileValidator:
    @staticmethod
    async def validate_file(file: UploadFile) -> Tuple[bool, str]:
        """Validate uploaded file"""
        try:
            # Check file extension
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in settings.ALLOWED_EXTENSIONS:
                return False, f"File type {file_ext} not supported. Allowed: {settings.ALLOWED_EXTENSIONS}"

            # Check file size
            file.file.seek(0, 2)  # Seek to end
            file_size = file.file.tell()
            file.file.seek(0)  # Reset to beginning

            if file_size > settings.MAX_FILE_SIZE:
                return False, f"File size {file_size} exceeds maximum allowed size {settings.MAX_FILE_SIZE}"

            if file_size == 0:
                return False, "File is empty"

            return True, "File is valid"

        except Exception as e:
            return False, f"Error validating file: {str(e)}"

    @staticmethod
    def validate_mime_type(file_path: str) -> Tuple[bool, str]:
        """Validate MIME type of saved file"""
        try:
            mime_type = magic.from_file(file_path, mime=True)
            allowed_mimes = {
                'application/pdf',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'application/msword',
                'text/plain'
            }

            if mime_type not in allowed_mimes:
                return False, f"MIME type {mime_type} not supported"

            return True, mime_type

        except Exception as e:
            return False, f"Error checking MIME type: {str(e)}"


file_validator = FileValidator()