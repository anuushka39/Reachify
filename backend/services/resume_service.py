#Checks whether the uploaded file is acceptable.
#Raises meaningful application exceptions when it isn't.
import pymupdf
from backend.core.exceptions import InvalidResumeError, ResumeTooLargeError, ResumeExtractionError

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

#Checks file type, size and PDF validity:- Checks: 
# 1. File extension ,2. Empty file ,3. Maximum file size ,4. Actual PDF validity ,5. Password protection
def validate_pdf(file_bytes, filename):
    # 1. doc nhi khula
    if not filename or not filename.lower().endswith(".pdf"):
        raise InvalidResumeError("Only PDF files are supported.")
    if not file_bytes:
        raise InvalidResumeError("Uploaded file is empty.")
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ResumeTooLargeError("Resume size cannot exceed 5 MB.")
    try: #2. doc khol liya now?
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            if document.needs_pass:
                raise InvalidResumeError(
                    "Password-protected PDFs are not supported.")
            if len(document) == 0:
                raise InvalidResumeError("PDF contains no pages.")
    except InvalidResumeError:
        raise
    except Exception as exc:
        raise InvalidResumeError(
            "The uploaded file is not a valid PDF."
        ) from exc

#Extracts text from PDF pages & returns Dictionary containing extracted text and page count.
def extract_text_from_pdf(file_bytes):
    try:
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            page_texts = []
            for page in document:
                text = page.get_text("text").strip()
                if text:
                    page_texts.append(text)
            extracted_text = "\n\n".join(page_texts)
            return {
                "page_count": len(document),
                "extracted_text": extracted_text
            }
    except Exception as exc:
        raise ResumeExtractionError(
            "Unable to extract text from the uploaded resume."
        ) from exc

#Coordinates the complete resume-processing workflow-Coordinates PDF validation and text extraction.
def process_resume(file_bytes, filename):
    validate_pdf(file_bytes, filename)
    result = extract_text_from_pdf(file_bytes)
    extracted_text = result["extracted_text"]
    # Determine extraction status
    if extracted_text.strip():
        extraction_status = "success"
        message = "Resume uploaded and text extracted successfully."
        warning = None
    else:
        extraction_status = "no_text_detected"
        message = "Resume uploaded, but no selectable text was detected."
        warning = (
            "This may be a scanned PDF. OCR isn't supported."
        )
    return {
        "filename": filename,
        "message": message,
        "page_count": result["page_count"],
        "extracted_text": extracted_text,
        "extraction_status": extraction_status,
        "warning": warning
    }
#use spaCy for language processing and organisation/date recognition, and use the ESCO skills dataset as an external vocabulary for skills. That means we don't maintain a Python list containing every skill ourselves.