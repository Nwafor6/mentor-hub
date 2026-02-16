from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
import os
from mentor_matching_system import MentorMatchingSystem

app = FastAPI(title="MentorHub API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Matcher Instance
matcher = MentorMatchingSystem()

@app.on_event("startup")
async def startup_event():
    """Load data and train model on startup."""
    try:
        # Construct path relative to this file
        base_dir = os.path.dirname(os.path.abspath(__file__))
        mentors_path = os.path.join(base_dir, "mentors.json")
        
        with open(mentors_path, "r") as f:
            mentors_data = json.load(f)
            
        matcher.load_mentors(mentors_data)
        matcher.train()
        print(f"Loaded {len(mentors_data)} mentors and trained model.")
    except Exception as e:
        print(f"Error loading data: {e}")
        # non-critical for development, but good to know
        pass # In production, maybe raise error

# --- Pydantic Models ---

class MenteeProfile(BaseModel):
    job_title: str
    tools: List[str]
    years_of_experience: int
    interests: List[str]
    bio: str

class MentorMatch(BaseModel):
    user_id: str
    job_title: str
    years_of_experience: int
    match_score: float
    bio: str
    tools: List[str]
    interests: List[str]

# --- Endpoints ---

@app.get("/api/meta")
async def get_metadata(job_title: Optional[str] = None):
    """Returns available options for frontend dropdowns, optionally filtered by job_title."""
    if not matcher.is_trained:
        raise HTTPException(status_code=503, detail="Model not trained yet.")
    
    # If job_title is provided, filter tools and interests
    if job_title:
        return {
             # We assume the user has already selected a job title, so we don't need to re-send titles
             # but we can send them anyway or just send the dependent data
            "job_titles": matcher.get_all_job_titles(), 
            "tools": matcher.get_related_tools(job_title),
            "interests": matcher.get_related_interests(job_title)
        }
        
    return {
        "job_titles": matcher.get_all_job_titles(),
        "tools": matcher.get_all_tools(),
        "interests": matcher.get_all_interests()
    }

@app.post("/api/match", response_model=List[MentorMatch])
async def find_matches(profile: MenteeProfile):
    """Finds top mentor matches for the given profile."""
    if not matcher.is_trained:
         raise HTTPException(status_code=503, detail="Model not trained yet.")
    
    # Convert Pydantic model to dict
    profile_dict = profile.dict()
    
    # Get matches
    matches = matcher.get_matches(profile_dict, top_n=5)
    return matches

@app.get("/api/mentors")
async def get_mentors(
    page: int = 1, 
    limit: int = 12, 
    role: Optional[str] = None, 
    tool: Optional[str] = None, 
    interest: Optional[str] = None
):
    """Returns a paginated list of mentors with optional filtering."""
    if not matcher.is_trained:
        raise HTTPException(status_code=503, detail="Model not trained yet.")
        
    mentors, total = matcher.get_mentors(page, limit, role, tool, interest)
    
    return {
        "data": mentors,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": (total + limit - 1) // limit
    }

@app.get("/")
def read_root():
    return {"status": "ok", "message": "MentorHub API is running"}
