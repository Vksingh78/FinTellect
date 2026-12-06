import os
import sys
import pandas as pd
import numpy as np
import joblib
import json
from datetime import datetime, timedelta
import tensorflow as tf
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

# ==============================
# LSTM Prediction Functionality
# ==============================
def run_lstm_forecast(stock_symbol: str, target_date_str: str):
    file_path = "lstm_models/NIFTY50_cleaned.csv"
    df = pd.read_csv(file_path, parse_dates=['Date'])

    try:
        target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
    except ValueError:
        print("Invalid date format! Please use YYYY-MM-DD.")
        exit()

    stock_df = df[df['Symbol'] == stock_symbol].sort_values(by='Date')
    if stock_df.empty:
        print(f"No data found for stock symbol {stock_symbol}")
        exit()

    last_date = stock_df['Date'].max().date()
    if target_date <= last_date:
        print(f"Target date must be after the last available date in the dataset: {last_date}")
        exit()

    models_dir = "lstm_models/models"
    model_filename = os.path.join(models_dir, f"{stock_symbol}_lstm_model.h5")
    scaler_filename = os.path.join(models_dir, f"{stock_symbol}_scaler.pkl")

    if not (os.path.exists(model_filename) and os.path.exists(scaler_filename)):
        print(f"Model or scaler for '{stock_symbol}' not found. Please train the model first.")
        exit()

    model = tf.keras.models.load_model(model_filename)
    scaler = joblib.load(scaler_filename)

    seq_length = 60
    if len(stock_df) < seq_length:
        print("Not enough data to create input sequence.")
        exit()

    last_60 = stock_df['Close'].values[-seq_length:]
    scaled_seq = scaler.transform(last_60.reshape(-1, 1))

    forecast_horizon = 7
    predictions = []
    confidence_scores = []
    input_seq = scaled_seq.copy()

    historical_volatility = stock_df['Close'].rolling(60).std().iloc[-1]

    for _ in range(forecast_horizon):
        input_seq_reshaped = np.reshape(input_seq, (1, seq_length, 1))
        pred_scaled = model.predict(input_seq_reshaped, verbose=0)
        pred_price = scaler.inverse_transform([[pred_scaled[0][0]]])[0][0]
        predictions.append(pred_price)
        window = predictions[-5:] if len(predictions) >= 5 else predictions
        confidence_score = max(0.0, min(1.0, 1 - (np.std(window) / (historical_volatility + 1e-6))))
        confidence_scores.append(confidence_score)
        input_seq = np.append(input_seq, [[pred_scaled[0][0]]], axis=0)[1:]

    avg_lstm_prediction = np.mean(predictions)
    avg_lstm_confidence = np.mean(confidence_scores)

    return stock_symbol, avg_lstm_prediction, avg_lstm_confidence

# ==============================
# Sentiment Analysis Functionality
# ==============================
def analyze_sentiment(text: str):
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

def get_sentiment(sentiment_text: str):
    analysis_result = analyze_sentiment(sentiment_text)
    finbert_sentiment = analysis_result[0]['label']
    finbert_confidence = analysis_result[0]['score']
    return finbert_sentiment, finbert_confidence

# ==============================
# Dynamic Weight Adjustment
# ==============================
def adjust_weights(finbert_sentiment, finbert_confidence, lstm_prediction, lstm_confidence, sentiment_match_rate, market_impact_factor=1.0):
    lstm_weight = 0.50
    if finbert_confidence >= 0.7:
        finbert_weight = min(0.50, finbert_confidence * sentiment_match_rate * market_impact_factor)
    else:
        finbert_weight = max(0.0, finbert_confidence * 0.5)
    lstm_weight = max(0.50, 1.0 - finbert_weight)
    adjusted_price = (finbert_weight * lstm_prediction) + (lstm_weight * lstm_prediction)
    return adjusted_price, {"FinBERT": round(finbert_weight * 100, 2), "LSTM": round(lstm_weight * 100, 2)}

# ==============================
# Main Combined Execution
# ==============================
def weighted_main(stock_symbol: str, target_date_str: str, sentiment_text: str):
    stock_symbol, avg_lstm_prediction, avg_lstm_confidence = run_lstm_forecast(stock_symbol, target_date_str)
    finbert_sentiment, finbert_confidence = get_sentiment(sentiment_text)
    sentiment_match_rate = 0.75
    market_impact_factor = 1.2
    adjusted_price, weight_distribution = adjust_weights(
        finbert_sentiment,
        finbert_confidence,
        avg_lstm_prediction,
        avg_lstm_confidence,
        sentiment_match_rate,
        market_impact_factor
    )
    return adjusted_price, weight_distribution