from fastapi import APIRouter, UploadFile, File, Request, status, HTTPException
from starlette.concurrency import run_in_threadpool
from backend.core.rate_limiter import limiter

from backend.models.schemas import ResumeUploadResponse
from backend.services.resume_service import process_resume, MAX_FILE_SIZE
from backend.services.resume_parser import parse_resume_text


router = APIRouter(prefix="/resume", tags=["Resume"])

#One more small improvement: PDF parsing is synchronous work. We shouldn't unnecessarily block the async request event loop while processing it.
#Think of this function as the reception desk. It receives the uploaded file, passes it to the service that knows how to process resumes, and sends the result back to the frontend.
@router.post("/upload", response_model=ResumeUploadResponse, status_code=status.HTTP_200_OK)
@limiter.limit("5/minute")
async def upload_resume(request: Request, file: UploadFile = File(...)):
    try:
        file_bytes = await file.read(MAX_FILE_SIZE + 1)
    finally:
        await file.close()
    result = await run_in_threadpool(process_resume, file_bytes, file.filename or "")
    # return result
#If we called process_resume()(syn fn) inside async endpoint,,,it would run on the event-loop thread and could block that thread while processing the PDF. ,run_in_threadpool() runs the synchronous function in a worker thread instead, so the event loop can continue handling other requests. It does not make the PDF processing itself asynchronous. It moves the blocking work off the event loop.
    # if result["extraction_status"] == "success": #feature 2
    try:
        parsed_profile = await run_in_threadpool(parse_resume_text, result["extracted_text"])
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Resume parsing is unavailable right now.")
    # else:
    #     parsed_profile = { "education": [], "skills": [], "experience": [], "companies": [], "interests": []}
    result["parsed_profile"] = parsed_profile
    return result 