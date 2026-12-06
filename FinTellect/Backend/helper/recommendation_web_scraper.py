import re
import json
from pydantic import BaseModel, Field
from groq import Groq
from config import Settings

class ExtractionResponse(BaseModel):
    financial_Health: str = Field(..., alias="Financial Health")
    market_sentiment: str = Field(..., alias="Market Sentiment")
    recommendation: str = Field(..., alias="Recommendation")

def recommend(stock_name: str):
    try:
        prompt = f"""You are a financial analyst. Provide a structured investment recommendation for {stock_name} stock (NSE India).
Return strictly JSON with keys: "Financial Health", "Market Sentiment", "Recommendation".
Be concise (2-3 sentences each)."""
        groq_client = Groq(api_key=Settings.GROQ_API_KEY)
        response = groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b", # Naya model use ho raha hai
            temperature=0.3,
        )
        response_content = response.choices[0].message.content
        json_match = re.search(r'\{.*\}', response_content, re.DOTALL)
        if not json_match:
            raise ValueError("No JSON found.")
        extraction_data = json.loads(json_match.group())
        extraction = ExtractionResponse.model_validate(extraction_data)
        return [None, extraction]
    except Exception as e:
        print(f"Error: {e}")
        default_extraction = ExtractionResponse.model_validate({
            "Financial Health": "Data unavailable — Groq API Error.",
            "Market Sentiment": "Data unavailable — Groq API Error.",
            "Recommendation": "Data unavailable — Groq API Error."
        })
        return [None, default_extraction]