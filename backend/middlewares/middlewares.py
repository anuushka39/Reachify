from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware



# Works across requests and responses.
# Good for CORS, request logging, request IDs and other cross-cutting concerns.
# Not where we should put PDF-specific validation.
# Approach	              How it works	                              When to use 
# Middleware /      Applies a limit across appn          Protecting the whole API
# global limit     	or broadly across routes	
# Endpoint-level 	Applies limit to selected 	         Protecting expensive operations, 
#limit                endpoints                          like resume uploads  
# 
# FastAPI supports middleware, and SlowAPI supports both endpoint decorators and middleware-based global limits.   



@app.get("/")
def home():
    return {"message": "Reachify API is running!"}


# app.include_router(chat.router)
# app.include_router(auth.router)