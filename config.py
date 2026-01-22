import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Config(BaseModel):
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    bio_abstraction_model: str = "llama-3.3-70b-versatile"
    mechanism_engineer_model: str = "llama-3.3-70b-versatile"
    ip_scout_model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2048

config = Config()

import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Config(BaseModel):
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    uspto_api_key: str = os.getenv("USPTO_API_KEY", "")
    bio_abstraction_model: str = "llama-3.3-70b-versatile"
    mechanism_engineer_model: str = "llama-3.3-70b-versatile"
    ip_scout_model: str = "llama-3.3-70b-versatile"
    temperature: float = 0.7
    max_tokens: int = 2048

config = Config()