import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

# Import database and agent modules
from app.database import init_db, get_schema_info
from app.agents.coordinator import run_agent_pipeline

# Load env variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize and seed database if it doesn't exist
    print("Starting up Smart Enterprise Analytics Backend...")
    try:
        init_db(force_reseed=False)
    except Exception as e:
        print(f"Error seeding database during startup: {e}")
    yield
    # Shutdown: Clean up resources if any
    print("Shutting down backend...")

app = FastAPI(
    title="Smart Enterprise Analytics Agent API",
    description="Multi-agent orchestration backend for querying SQLite database in natural language using the Gemini API.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for React frontend (development and preview ports)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    question: str

class SeedRequest(BaseModel):
    force_reseed: bool = False

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Smart Enterprise Analytics Agent Backend"}

@app.get("/api/schema")
async def get_schema():
    """Returns the structured database schema for the frontend Schema Explorer."""
    try:
        _, structured_schema = get_schema_info()
        return {"success": True, "schema": structured_schema}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch schema: {str(e)}")

@app.post("/api/query")
async def run_query(request: QueryRequest):
    """Processes natural language user query through the multi-agent pipeline."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Query question cannot be empty.")
        
    try:
        result = run_agent_pipeline(request.question)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Agent pipeline execution failed: {str(e)}")

@app.post("/api/seed")
async def reseed_database(request: SeedRequest = SeedRequest()):
    """Manually triggers database re-seeding."""
    try:
        init_db(force_reseed=request.force_reseed)
        _, structured_schema = get_schema_info()
        return {
            "success": True, 
            "message": "Database seeded successfully.",
            "schema": structured_schema
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database seeding failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    # Start local development server
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
