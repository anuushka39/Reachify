from fastapi import FastAPI
from backend.core.rate_limiter import limiter

from backend.core.exception_handlers import register_exception_handlers
from backend.routers import resume, profile

#Use FastAPI's lifespan to initialize the tables when the application starts:
from contextlib import asynccontextmanager
from backend.database.init_db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Reachify API",version="1.0.0", lifespan=lifespan,)
app.state.limiter = limiter
register_exception_handlers(app)

@app.get("/")
async def root():
    return {"message": "Reachify API is Working"}

app.include_router(resume.router) 
app.include_router(profile.router)
