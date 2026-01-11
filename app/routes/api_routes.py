"""
API routes module.
Handles document upload and agent APIs.
"""
from flask import Blueprint, request, jsonify, current_app
from app.services.document_service import DocumentService
import json
import os
from datetime import datetime
from uuid import uuid4

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.route("/upload", methods=["POST"])
def upload_document():
    """
    Handle document upload request.
    
    Expected request format:
    - Files: 'file' (the document to upload)
    - Form data: 'category' (document category: PAN, AADHAAR, etc.)
    
    Returns:
        JSON response with status and message
    """
    # Validate request
    if "file" not in request.files:
        return jsonify({"success": False, "message": "No file provided"}), 400
    
    if "category" not in request.form:
        return jsonify({"success": False, "message": "No category specified"}), 400
    
    file = request.files["file"]
    category = request.form.get("category", "").upper()
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    
    # Validate file
    is_valid, validation_message = DocumentService.validate_file(file, category, upload_folder)
    if not is_valid:
        return jsonify({"success": False, "message": validation_message}), 400
    
    # Save file
    success, save_message, filepath = DocumentService.save_file(file, category, upload_folder)
    
    if success:
        return jsonify({
            "success": True,
            "message": save_message,
            "filepath": filepath,
            "category": category
        }), 200
    else:
        return jsonify({"success": False, "message": save_message}), 500


@api_bp.route("/upload-multiple", methods=["POST"])
def upload_multiple_documents():
    """
    Handle multiple document upload in a single request.
    Expects form-data with repeated 'files' fields and repeated 'categories' fields
    (same order). Example:
      files: <file1>, files: <file2>, ...
      categories: PAN_CARD, categories: AADHAAR_CARD, ...
    """
    if "files" not in request.files:
        return jsonify({"success": False, "message": "No files provided"}), 400

    files = request.files.getlist("files")
    categories = request.form.getlist("categories")

    # If categories are provided ensure counts match
    if categories and len(categories) != len(files):
        return jsonify({"success": False, "message": "Number of categories does not match number of files"}), 400

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    results = []

    # Parse metadata fields
    metadata_fields = [
        "applicant_type",
        "loan_amount",
        "property_value",
        "credit_score",
        "net_monthly_salary",
        "proposed_emi",
        "existing_emi",
        "avg_net_profit_3y",
        "business_age_years",
        "annual_agri_income",
        "proposed_emi_business",
        "credit_score_farmer",
        "kcc_overdue",
    ]
    metadata = {k: request.form.get(k) for k in metadata_fields}

    # Server-side business-rule validation before saving files
    applicant_type = (metadata.get("applicant_type") or "").upper()
    # Required categories mapping
    required_categories = {"PAN_CARD"}
    if applicant_type == "SALARIED":
        required_categories.add("SALARY_SLIP")
    elif applicant_type == "BUSINESS":
        required_categories.update({"BUSINESS_REGISTRATION", "FINANCIAL_STATEMENT"})
    elif applicant_type == "FARMER":
        required_categories.add("KISAN_CREDIT_CARD_STMT")

    provided_categories = set((c or "").upper() for c in categories)
    missing_cats = [c for c in required_categories if c and c not in provided_categories]
    if missing_cats:
        return jsonify({"success": False, "message": f"Missing required document categories: {', '.join(missing_cats)}", "metadata": metadata}), 400

    # Numeric/field validation per applicant type
    def to_number(val):
        if val is None or val == "":
            return None
        try:
            return float(val)
        except Exception:
            return None

    # credit score required for SALARIED and BUSINESS
    if applicant_type in ("SALARIED", "BUSINESS"):
        cs = to_number(metadata.get("credit_score") or metadata.get("credit_score_farmer"))
        if cs is None or cs <= 0:
            return jsonify({"success": False, "message": "credit_score is required and must be a positive number for Salaried and Business applicants.", "metadata": metadata}), 400

    if applicant_type == "SALARIED":
        net_sal = to_number(metadata.get("net_monthly_salary"))
        if net_sal is None or net_sal <= 0:
            return jsonify({"success": False, "message": "net_monthly_salary is required and must be > 0 for salaried applicants.", "metadata": metadata}), 400

    if applicant_type == "BUSINESS":
        avg_profit = to_number(metadata.get("avg_net_profit_3y"))
        biz_age = to_number(metadata.get("business_age_years"))
        if avg_profit is None or avg_profit <= 0:
            return jsonify({"success": False, "message": "avg_net_profit_3y is required and must be > 0 for business applicants.", "metadata": metadata}), 400
        if biz_age is None or biz_age <= 0:
            return jsonify({"success": False, "message": "business_age_years is required and must be > 0 for business applicants.", "metadata": metadata}), 400

    if applicant_type == "FARMER":
        annual = to_number(metadata.get("annual_agri_income"))
        if annual is None or annual <= 0:
            return jsonify({"success": False, "message": "annual_agri_income is required and must be > 0 for farmer applicants.", "metadata": metadata}), 400

    # Proceed to validate and save files
    for idx, file in enumerate(files):
        category = categories[idx].upper() if categories and idx < len(categories) else ""

        is_valid, validation_message = DocumentService.validate_file(file, category, upload_folder)
        if not is_valid:
            results.append({"filename": getattr(file, "filename", None), "success": False, "message": validation_message})
            continue

        success, save_message, filepath = DocumentService.save_file(file, category, upload_folder)
        results.append({"filename": getattr(file, "filename", None), "success": success, "message": save_message, "filepath": filepath})

    failed = [r for r in results if not r.get("success")]
    if failed:
        return jsonify({"success": False, "results": results, "metadata": metadata}), 400

    # Persist metadata and results to a JSON file for this submission
    try:
        submission_id = uuid4().hex
        timestamp = datetime.utcnow().isoformat() + "Z"
        record = {
            "submission_id": submission_id,
            "timestamp": timestamp,
            "applicant_type": applicant_type,
            "metadata": metadata,
            "results": results,
        }
        meta_filename = f"submission_{submission_id}.json"
        meta_path = os.path.join(upload_folder, meta_filename)
        with open(meta_path, "w", encoding="utf-8") as fh:
            json.dump(record, fh, ensure_ascii=False, indent=2)
    except Exception as e:
        # If persistence fails, still return success for uploads but include warning
        return jsonify({"success": True, "results": results, "metadata": metadata, "warning": f"Failed to persist metadata: {e}"}), 200

    return jsonify({"success": True, "results": results, "metadata": metadata, "submission_id": submission_id, "metadata_file": meta_filename}), 200


@api_bp.route("/documents", methods=["GET"])
def get_documents():
    """
    Get list of uploaded documents.
    
    Returns:
        JSON response with documents organized by category
    """
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    documents = DocumentService.get_documents(upload_folder)
    
    return jsonify({
        "success": True,
        "documents": documents
    }), 200


@api_bp.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON response indicating service health
    """
    return jsonify({
        "status": "healthy",
        "message": "Document service is running"
    }), 200
