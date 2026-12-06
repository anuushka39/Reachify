class ResumeError(Exception):
    """Base exception for resume-related errors."""
#these classes inherit from Python's built-in Exception class.
class InvalidResumeError(ResumeError):
    """Raised when the uploaded file is not a valid supported PDF."""

class ResumeTooLargeError(ResumeError):
    """Raised when the uploaded file exceeds the size limit."""

class ResumeExtractionError(ResumeError):
    """Raised when text extraction from a valid PDF fails."""