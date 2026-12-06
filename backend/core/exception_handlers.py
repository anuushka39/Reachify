from fastapi import Request
from fastapi.responses import JSONResponse

#SlowAPI raises its own RateLimitExceeded exception when the limit is crossed-We need to register its handler too.
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from backend.core.exceptions import  InvalidResumeError, ResumeTooLargeError, ResumeExtractionError

#Convert exceptions returned from services into consistent HTTP error responses.
#Keep response formatting separate from business logic.

async def invalid_resume_handler( request: Request, exc: InvalidResumeError):
    return JSONResponse( status_code=400, content={
            "success": False,
            "error": "INVALID_RESUME",
            "message": str(exc)
        }
    )


async def resume_too_large_handler(request: Request,exc: ResumeTooLargeError):
    return JSONResponse(
        status_code=413,
        content={
            "success": False,
            "error": "FILE_TOO_LARGE",
            "message": str(exc)
        }
    )

async def resume_extraction_handler( request: Request, exc: ResumeExtractionError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": "EXTRACTION_FAILED",
            "message": str(exc)
        }
    )
#FastAPI uses the class itself to identify which handler should run when that particular exception is raised.
def register_exception_handlers(app):
    app.add_exception_handler(InvalidResumeError, invalid_resume_handler)
    app.add_exception_handler(ResumeTooLargeError, resume_too_large_handler)
    app.add_exception_handler(ResumeExtractionError, resume_extraction_handler)
    app.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)