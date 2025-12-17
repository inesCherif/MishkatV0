from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import time
import logging
import os
import sys
from pathlib import Path

# Add src to python path to ensure imports work correctly
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from src.search.search_engine import SearchEngine

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("api")

app = FastAPI(title="Hadith Search Engine API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static Files
# Assuming this file is in src/api/server.py
base_dir = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(base_dir / "static")), name="static")

# Templates
templates = Jinja2Templates(directory=str(base_dir / "templates"))

# Global Search Engine
search_engine = None

@app.on_event("startup")
async def startup_event():
    global search_engine
    # Data dir is ../../../data relative to src/api/server.py
    project_root = base_dir.parent.parent
    data_dir = project_root / "data"
    logger.info(f"Initializing Search Engine with data from: {data_dir}")
    search_engine = SearchEngine(str(data_dir))

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.2f}ms")
    return response

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/search")
async def search(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    mode: str = Query("AND", regex="^(AND|OR)$")
):
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    results = search_engine.search(q, mode=mode, limit=limit)
    return results

@app.get("/hadith/{hadith_id}")
async def get_hadith(hadith_id: str):
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    if hadith_id in search_engine.hadiths_data:
        return search_engine.hadiths_data[hadith_id]
    
    raise HTTPException(status_code=404, detail="Hadith not found")

@app.get("/health")
async def health():
    return {"status": "ok"}
