from pydantic import BaseModel
from typing import Literal

#we're defining the output schema, not the input schema. 
# coz to this API is PDF file, which FastAPI receives using UploadFile and File(...) in the router.
class ResumeUploadResponse(BaseModel):
    filename: str
    message: str
    page_count: int
    extracted_text: str
    extraction_status: Literal["success", "no_text_detected"]
    warning: str | None = None

