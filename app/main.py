from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from app.config import settings
from app.routers import items, auth

# 1. Initialize FastAPI App with explicit Docs and ReDoc URL configuration
app = FastAPI(
    title=settings.app_name,
    description="A modern, high-performance API starter template built with FastAPI.",
    version="1.0.0",
    docs_url="/docs",      # Explicitly configure Swagger UI endpoint
    redoc_url="/redoc",    # Explicitly configure ReDoc endpoint
)

# 2. Configure CORS Middleware
# To prevent block errors when fetching from frontend or documentation:
# - Option A (Default): allow_origins=["*"] and allow_credentials=False. 
#   This allows any client to make requests (standard for public/token APIs).
# - Option B: If you need to send cookies/credentials, list explicit origins instead of ["*"] and set allow_credentials=True.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Allows all origins
    allow_credentials=False,   # Must be False if allow_origins is ["*"]
    allow_methods=["*"],      # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],      # Allows all HTTP headers
)

# Include existing Routers
app.include_router(auth.router)
app.include_router(items.router)

# 3. Simple test models and endpoints for Swagger/ReDoc verification
class DemoItem(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    is_active: bool = True

@app.get("/", tags=["General"])
async def root():
    """Root endpoint to check API status and documentation links."""
    return {
        "message": f"Welcome to the {settings.app_name}!",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "status": "healthy"
    }

@app.post("/demo/test-schema", response_model=dict, status_code=201, tags=["Demo"])
async def test_schema(item: DemoItem):
    """
    Demo POST endpoint to verify Pydantic schema parsing in Swagger UI and ReDoc.
    Accepts a DemoItem payload and returns the received data with a status message.
    """
    return {
        "message": "Data received successfully!",
        "data": item
    }

