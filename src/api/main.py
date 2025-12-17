from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from .search_engine import SearchEngine
from .models import SearchResponse

app = FastAPI(title="Offline Hadith Search Engine", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Search Engine instance
search_engine = None

@app.on_event("startup")
async def startup_event():
    global search_engine
    # Assuming data is in ../../data relative to this file
    # Adjust path as necessary based on where the app is run from
    # Ideally, pass via env var or config
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    data_dir = os.path.join(base_dir, "data")
    search_engine = SearchEngine(data_dir)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Max results to return")
):
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    return search_engine.search(q, limit)
