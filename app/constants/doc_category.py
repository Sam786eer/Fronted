"""
Document category constants.
Defines supported document types for the application.
"""

DOC_CATEGORIES = {
    "PAN": {
        "name": "PAN Card",
        "description": "Permanent Account Number",
        "max_size": 5 * 1024 * 1024,  # 5MB
    },
    "AADHAAR": {
        "name": "Aadhaar Card",
        "description": "Unique Identification Number",
        "max_size": 5 * 1024 * 1024,  # 5MB
    },
    "PASSPORT": {
        "name": "Passport",
        "description": "Travel Document",
        "max_size": 10 * 1024 * 1024,  # 10MB
    },
    "DRIVING_LICENSE": {
        "name": "Driving License",
        "description": "Driving Authorization",
        "max_size": 5 * 1024 * 1024,  # 5MB
    },
    "VOTER_ID": {
        "name": "Voter ID",
        "description": "Voting Authorization",
        "max_size": 5 * 1024 * 1024,  # 5MB
    },

    # Additional document keys used by the upload form
    "PAN_CARD": {
        "name": "PAN Card",
        "description": "Permanent Account Number",
        "max_size": 5 * 1024 * 1024,
    },
    "AADHAAR_CARD": {
        "name": "Aadhaar Card",
        "description": "Unique Identification Number",
        "max_size": 5 * 1024 * 1024,
    },
    "UTILITY_BILL": {
        "name": "Utility Bill",
        "description": "Address proof from utility provider",
        "max_size": 5 * 1024 * 1024,
    },
    "RENT_AGREEMENT": {
        "name": "Rent Agreement",
        "description": "Rented property agreement",
        "max_size": 5 * 1024 * 1024,
    },
    "SALARY_SLIP": {
        "name": "Salary Slip",
        "description": "Employee salary slip (monthly)",
        "max_size": 5 * 1024 * 1024,
    },
    "FORM_16": {
        "name": "Form 16",
        "description": "Tax certificate from employer",
        "max_size": 5 * 1024 * 1024,
    },
    "BANK_STATEMENT": {
        "name": "Bank Statement",
        "description": "Bank account statement",
        "max_size": 10 * 1024 * 1024,
    },
    "ITR_V": {
        "name": "ITR-V",
        "description": "Income Tax Return acknowledgement",
        "max_size": 10 * 1024 * 1024,
    },
    "BUSINESS_REGISTRATION": {
        "name": "Business Registration",
        "description": "GST / Shop Act registration docs",
        "max_size": 10 * 1024 * 1024,
    },
    "FINANCIAL_STATEMENT": {
        "name": "Financial Statement",
        "description": "Business financials / P&L",
        "max_size": 10 * 1024 * 1024,
    },
    "LAND_RECORD": {
        "name": "Land Record",
        "description": "Proof of land ownership",
        "max_size": 10 * 1024 * 1024,
    },
    "CROP_SALE_RECEIPT": {
        "name": "Crop Sale Receipt",
        "description": "Evidence of agricultural income",
        "max_size": 10 * 1024 * 1024,
    },
    "KISAN_CREDIT_CARD_STMT": {
        "name": "Kisan Credit Card Statement",
        "description": "KCC transaction statement",
        "max_size": 10 * 1024 * 1024,
    },
}

ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png", "tiff"}
