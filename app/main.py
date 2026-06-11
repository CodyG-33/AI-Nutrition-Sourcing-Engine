from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.scoring.engine import ScoringEngine
from app.scoring.models import SourcingScoreResponse
import os

app = FastAPI(title="Sourcing Intelligence API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = ScoringEngine()

@app.get("/api/score", response_model=SourcingScoreResponse)
async def get_score(query: str):
    if not query:
        raise HTTPException(status_code=400, detail="Query parameter is required")
    return await engine.score_product(query)

# Mount static files for the demo UI
static_dir = os.path.join(os.path.dirname(__file__), '..', 'static')
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
