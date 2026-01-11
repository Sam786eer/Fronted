"""
Document service module.
Handles document upload validation and processing.
"""
import os
from typing import Dict, List, Optional, Tuple
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from app.constants.doc_category import DOC_CATEGORIES, ALLOWED_EXTENSIONS


class DocumentService:
    """Service for handling document operations."""
    
    @staticmethod
    def validate_file(
        file: FileStorage,
        category: str,
        upload_folder: str
    ) -> Tuple[bool, str]:
        """
        Validate uploaded file before processing.
        
        Args:
            file: FileStorage object from Flask request
            category: Document category (PAN, AADHAAR, etc.)
            upload_folder: Path to upload directory
            
        Returns:
            Tuple of (is_valid: bool, message: str)
        """
        # Safely read filename (FileStorage.filename can be None according to types)
        filename = getattr(file, "filename", "") or ""

        # Check if file exists
        if not file or filename == "":
            return False, "No file selected"
        
        # Check category
        if category not in DOC_CATEGORIES:
            return False, f"Invalid category: {category}"
        
        # Check file extension
        if not DocumentService._allowed_file(filename):
            allowed = ", ".join(ALLOWED_EXTENSIONS)
            return False, f"Invalid file type. Allowed: {allowed}"
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        max_size = DOC_CATEGORIES[category]["max_size"]
        if file_size > max_size:
            return False, f"File too large. Maximum size: {max_size / 1024 / 1024}MB"
        
        return True, "File validation passed"
    
    @staticmethod
    def _allowed_file(filename: str) -> bool:
        """
        Check if file extension is allowed.
        
        Args:
            filename: Name of the file
            
        Returns:
            True if file extension is allowed, False otherwise
        """
        return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    
    @staticmethod
    def save_file(
        file: FileStorage,
        category: str,
        upload_folder: str
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Save uploaded file to disk.
        
        Args:
            file: FileStorage object from Flask request
            category: Document category
            upload_folder: Path to upload directory
            
        Returns:
            Tuple of (success: bool, message: str, filename: Optional[str])
        """
        raw_name = getattr(file, "filename", "") or ""
        filename = secure_filename(raw_name)
        if not filename:
            return False, "Invalid filename", None
        
        # Create category folder
        category_folder = os.path.join(upload_folder, category.lower())
        os.makedirs(category_folder, exist_ok=True)
        
        # Save file
        filepath = os.path.join(category_folder, filename)
        try:
            file.save(filepath)
            return True, "File uploaded successfully", filepath
        except Exception as e:
            return False, f"Upload failed: {str(e)}", None
    
    @staticmethod
    def get_documents(upload_folder: str) -> Dict[str, List[str]]:
        """
        Get list of uploaded documents by category.
        
        Args:
            upload_folder: Path to upload directory
            
        Returns:
            Dictionary with categories as keys and list of filenames as values
        """
        documents = {}
        
        if not os.path.exists(upload_folder):
            return documents
        
        for category in DOC_CATEGORIES.keys():
            category_folder = os.path.join(upload_folder, category.lower())
            if os.path.exists(category_folder):
                files = os.listdir(category_folder)
                documents[category] = files
            else:
                documents[category] = []
        
        return documents
