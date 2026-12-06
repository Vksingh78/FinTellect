from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

def analyze_sentiment(text: str):
    # Agar text khali hai, toh default Neutral return karo
    if not text or str(text).strip() == "" or text == "No relevant news content available.":
        return [{"label": "NEUTRAL", "score": 0.5}]

    model_name = "StephanAkkerman/FinTwitBERT-sentiment"
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSequenceClassification.from_pretrained(model_name)
    sentiment_pipeline = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)
    
    try:
        result = sentiment_pipeline(str(text))
        return result
    except Exception:
        return [{"label": "NEUTRAL", "score": 0.5}]