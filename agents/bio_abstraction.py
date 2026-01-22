from groq import Groq
from typing import Dict
import json
from config import config
from utils.prompts import BIO_ABSTRACTION_PROMPT

class BioAbstractionAgent:
    def __init__(self):
        self.client = Groq(api_key=config.groq_api_key)
        self.model = config.bio_abstraction_model
    
    def process(self, problem: str) -> Dict:
        """
        Translates engineering problem into biological search parameters.
        """
        prompt = BIO_ABSTRACTION_PROMPT.format(problem=problem)
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert in biomimicry and biological systems."},
                {"role": "user", "content": prompt}
            ],
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result