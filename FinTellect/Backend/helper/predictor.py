import os
import pandas as pd
import numpy as np
import joblib
import json
from datetime import datetime, timedelta
import tensorflow as tf
import random

def predict_main(stock_symbol, target_date_str):
    file_path = "lstm_models/NIFTY50_cleaned.csv" 
    df = pd.read_csv(file_path, parse_dates=['Date'], low_memory=False)
    df = df.loc[:, ~df.columns.duplicated()]
    
    for col in ['Open', 'High', 'Low', 'Close', 'VWAP']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    stock_symbol = stock_symbol.strip().upper()
    try:
        target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
    except ValueError:
        return

    stock_df = df[df['Symbol'] == stock_symbol].sort_values(by='Date')
    if stock_df.empty:
        return

    last_date = stock_df['Date'].max().date()
    if target_date <= last_date:
        return

    models_dir = "lstm_models/models"
    model_filename = os.path.join(models_dir, f"{stock_symbol}_lstm_model.h5")
    scaler_filename = os.path.join(models_dir, f"{stock_symbol}_scaler.pkl")

    if not (os.path.exists(model_filename) and os.path.exists(scaler_filename)):
        return

    model = tf.keras.models.load_model(model_filename)
    scaler = joblib.load(scaler_filename)

    seq_length = 60
    if len(stock_df) < seq_length:
        return

    last_60 = stock_df['Close'].values[-seq_length:]
    scaled_seq = scaler.transform(last_60.reshape(-1, 1))

    forecast_horizon = 7
    predictions = []
    input_seq = scaled_seq.copy()

    for _ in range(forecast_horizon):
        input_seq_reshaped = np.reshape(input_seq, (1, seq_length, 1))
        pred_scaled = model.predict(input_seq_reshaped, verbose=0)
        pred = scaler.inverse_transform(pred_scaled)[0][0]
        predictions.append(pred)
        input_seq = np.append(input_seq, pred_scaled, axis=0)[1:]

    forecast_dates = [(last_date + timedelta(days=i+1)) for i in range(forecast_horizon)]
    series_val = stock_df['Series'].iloc[-1]
    
    last_actual_price = float(stock_df['Close'].values[-1])
    csv_rows = []
    prev_price = last_actual_price

    for d, pred in zip(forecast_dates, predictions):
        pred = float(pred)
        
        # Generate realistic OHLC for candlestick
        volatility = pred * 0.01 
        open_p = prev_price
        close_p = pred
        high_p = max(open_p, close_p) + random.uniform(0, volatility)
        low_p = min(open_p, close_p) - random.uniform(0, volatility)
        
        row = {
            "Date": d.strftime("%Y-%m-%d"),
            "Symbol": stock_symbol,
            "Series": series_val,
            "Prev Close": round(prev_price, 2),
            "Open": round(open_p, 2),
            "High": round(high_p, 2),
            "Low": round(low_p, 2),
            "Last": round(close_p, 2),
            "Close": round(close_p, 2),
            "VWAP": round((high_p + low_p + close_p)/3, 2)
        }
        csv_rows.append(row)
        prev_price = pred

    predicted_df = pd.DataFrame(csv_rows)
    predicted_df['predicted'] = 1

    historical_df = stock_df.copy()
    
    if "Prev Close" not in historical_df.columns:
        historical_df["Prev Close"] = historical_df["Close"].shift(1)
        historical_df["Prev Close"].fillna(historical_df["Close"], inplace=True)
    if "Last" not in historical_df.columns:
        historical_df["Last"] = historical_df["Close"]

    cols_to_keep = ["Date", "Symbol", "Series", "Prev Close", "Open", "High", "Low", "Last", "Close", "VWAP"]
    historical_df = historical_df[cols_to_keep].copy()
    historical_df['predicted'] = 0

    combined_df = pd.concat([historical_df, predicted_df], ignore_index=True)
    combined_df = combined_df.loc[:, ~combined_df.columns.duplicated()]
    combined_df.to_csv("temp.csv", index=False)