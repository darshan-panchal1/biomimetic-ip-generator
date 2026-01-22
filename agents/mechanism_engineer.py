from groq import Groq
from typing import Dict
from config import config
from utils.prompts import MECHANISM_ENGINEER_PROMPT

class MechanismEngineerAgent:
    def __init__(self):
        self.client = Groq(api_key=config.groq_api_key)
        self.model = config.mechanism_engineer_model
    
    def process(self, biological_data: Dict) -> str:
        """
        Translates biological strategy into technical engineering description.
        """
        prompt = MECHANISM_ENGINEER_PROMPT.format(
            organism=biological_data.get("organism", "Unknown"),
            structure=biological_data.get("structure", ""),
            description=biological_data.get("description", "")
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a mechanical engineer specializing in design translation."},
                {"role": "user", "content": prompt}
            ],
            temperature=config.temperature,
            max_tokens=config.max_tokens
        )
        
        return response.choices[0].message.content.strip()