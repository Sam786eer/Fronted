"""
UI routes module.
Handles HTML page rendering for the user interface.
"""
from flask import Blueprint, render_template, current_app
from app.services.document_service import DocumentService

ui_bp = Blueprint("ui", __name__)


@ui_bp.route("/")
def index():
    """
    Render the home page.
    
    Returns:
        Rendered HTML template
    """
    return render_template("index.html")


@ui_bp.route("/upload")
def upload_page():
    """
    Render the document upload page.
    
    Returns:
        Rendered HTML template with document categories
    """
    from app.constants.doc_category import DOC_CATEGORIES
    return render_template("document_upload.html", categories=DOC_CATEGORIES)


@ui_bp.route("/documents")
def documents_page():
    """
    Render the documents listing page.
    
    Returns:
        Rendered HTML template with uploaded documents
    """
    documents = DocumentService.get_documents(current_app.config["UPLOAD_FOLDER"])
    return render_template("index.html", documents=documents)
