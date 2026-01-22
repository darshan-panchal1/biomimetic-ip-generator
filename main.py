from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
import uvicorn
from config import config
from graph.workflow import create_biomimetic_workflow

app = FastAPI(
    title="Biomimetic IP Generator",
    description="AI-powered system for generating patent-safe biomimetic engineering solutions",
    version="1.0.0"
)

class ProblemRequest(BaseModel):
    problem: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "problem": "I need a way to passively cool a building in a desert environment"
            }
        }

class GenerationResponse(BaseModel):
    problem: str
    biological_inspiration: Dict
    proposed_design: str
    ip_clearance: Dict
    recommendation: str

# Initialize workflow
workflow = None

@app.on_event("startup")
async def startup_event():
    global workflow
    print(" Initializing Biomimetic IP Generator workflow...")
    workflow = create_biomimetic_workflow()
    print(" Workflow initialized successfully!")

@app.get("/")
async def root():
    return {
        "message": "Biomimetic IP Generator API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "generate": "/api/generate (POST)",
            "health": "/health (GET)",
            "docs": "/docs (GET)"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "biomimetic-ip-generator",
        "workflow_loaded": workflow is not None
    }

@app.post("/api/generate", response_model=GenerationResponse)
async def generate_solution(request: ProblemRequest):
    """
    Generate a biomimetic engineering solution with patent clearance check.
    
    Args:
        request: Problem statement
        
    Returns:
        Complete analysis with biological inspiration, technical design, and IP clearance
    """
    try:
        print(f"\n{'='*70}")
        print(f" Starting Biomimetic IP Generation")
        print(f"{'='*70}")
        print(f"Problem: {request.problem}\n")
        
        # Initialize state
        initial_state = {
            "problem": request.problem,
            "bio_query": {},
            "biological_strategy": {},
            "technical_description": "",
            "patent_results": "",
            "ip_analysis": {},
            "final_output": {}
        }
        
        # Run workflow
        final_state = workflow.invoke(initial_state)
        
        print(f"\n{'='*70}")
        print(f" Generation Complete!")
        print(f"{'='*70}\n")
        
        return GenerationResponse(**final_state["final_output"])
        
    except Exception as e:
        print(f" Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║         Biomimetic IP Generator - Starting Server            ║
    ║                                                              ║
    ║  A Sequential Multi-Agent System for Patent-Safe            ║
    ║  Biomimetic Engineering Solutions                           ║
    ╚═══════════════════════════════════════════════════════════════╝
    
     Server will start on: http://localhost:8000
     API Documentation: http://localhost:8000/docs
    
      REQUIRED API KEYS:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. GROQ_API_KEY
       → Get from: https://console.groq.com/keys
       → Used for: AI agents (Bio-Abstraction, Mechanism Engineer, IP Scout)
       
    2. USPTO_API_KEY (for real patent data)
       → Request from: https://patentsview.org/apis/keyrequest
       → Used for: Real-time patent searches
       → Note: Without this, system uses mock patent data
    
     Add both keys to your .env file:
       GROQ_API_KEY=your_groq_key_here
       USPTO_API_KEY=your_uspto_key_here
    
    """)
    
    # Verify keys are loaded
    if not config.groq_api_key:
        print("      WARNING: GROQ_API_KEY not found in .env file!")
        print("    → System will fail without Groq API key\n")
    
    if not config.uspto_api_key:
        print("    ℹ️  INFO: USPTO_API_KEY not found in .env file")
        print("    → System will use mock patent data for demonstration\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )