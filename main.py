from fastapi import FastAPI
from backend.core.rate_limiter import limiter

from backend.routers import resume 
from backend.core.exception_handlers import register_exception_handlers

app = FastAPI(title="Reachify API",version="1.0.0")
app.state.limiter = limiter
register_exception_handlers(app)

@app.get("/")
async def root():
    return {"message": "Reachify API is Working"}

app.include_router(resume.router) 