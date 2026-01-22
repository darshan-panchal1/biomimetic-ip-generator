from groq import Groq
from typing import Dict
import json
from config import config
from utils.prompts import IP_SCOUT_PROMPT

class IPScoutAgent:
    def __init__(self):
        self.client = Groq(api_key=config.groq_api_key)
        self.model = config.ip_scout_model
    
    def process(self, technical_description: str, patent_results: str) -> Dict:
        """
        Analyzes patent landscape and provides clearance guidance.
        """
        prompt = IP_SCOUT_PROMPT.format(
            technical_description=technical_description,
            patent_results=patent_results
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a patent attorney specializing in IP clearance."},
                {"role": "user", "content": prompt}
            ],
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result