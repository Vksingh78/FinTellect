import uuid
import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from helper.query_processing import QueryProcessor
from api_endpoints.news_api import fetch_news
from sentiment_analysis.sentiment import analyze_sentiment
from helper.citations import main
from helper.recommendation_web_scraper import recommend
from helper.predictor import predict_main
import plotly.graph_objects as go
import pandas as pd
from weighted_response.weighted import weighted_main
from api_endpoints.summary import get_insights_from_groq
import json
import base64
import numpy as np
from helper.session_manager import SessionManager

# IMPORT YFINANCE FOR LIVE DATA
import yfinance as yf

app = Flask(__name__)
CORS(app)
session_manager = SessionManager()

@app.route('/query', methods=['POST'])
def process_query():
    data = request.get_json()
    if not data or 'query' not in data:
        return jsonify({"error": "Query not provided"}), 400
    session_id = data.get("session_id")
    if not session_id or session_manager.get_session(session_id) is None:
        session_id = session_manager.create_session()
    else:
        session_manager.reset_session(session_id)
    session = session_manager.get_session(session_id)
    session.user_query = data['query']
    query_processor = QueryProcessor()
    session.extracted = query_processor.process_query(session.user_query)
    session.stock = session.extracted.stock
    return jsonify({"result": "Query processed successfully.", "session_id": session_id})

@app.route('/query_concurrent', methods=['GET'])
def process_query_concurrent():
    session_id = request.args.get("session_id")
    session = session_manager.get_session(session_id)
    if not session:
        return jsonify({"error": "No session found."}), 400
    
    try:
        news_result = fetch_news(session.extracted.news)
        results = {"news": news_result}
        news_articles = results.get("news", {}).get("articles", [])
    except Exception as exc:
        results = {"news": {"error": str(exc)}}
        news_articles = []

    if news_articles:
        article = news_articles[0]
        content = article.get("content")
        description = article.get("description")
        title = article.get("title")
        
        if content:
            session.news_analysis = content
        elif description:
            session.news_analysis = description
        elif title:
            session.news_analysis = title
        else:
            session.news_analysis = "No relevant news content available."
    else:
        session.news_analysis = "No relevant news content available."
        
    return jsonify({"result": results})

@app.route('/sentiment', methods=['GET'])
def get_sentiment():
    session_id = request.args.get("session_id")
    session = session_manager.get_session(session_id)
    if not session:
         return jsonify({"error": "No session found."}), 400
    sentiment_result = analyze_sentiment(session.news_analysis)
    for item in sentiment_result:
         session.sentiment = item['label']
    return jsonify({"result": sentiment_result})

@app.route('/validations', methods=['GET'])
def get_validations():
    session_id = request.args.get("session_id")
    session = session_manager.get_session(session_id)
    if not session:
         return jsonify({"error": "No session found."}), 400
    if session.citations is None:
        session.citations = main(session.stock)
    if isinstance(session.citations, Exception):
        return jsonify({"result": str(session.citations)})
    return jsonify({"result": session.citations})

@app.route('/graphs', methods=['GET'])
def get_graphs():
    session_id = request.args.get("session_id")
    timeframe = request.args.get("timeframe", "1M")
    session = session_manager.get_session(session_id)
    if not session:
         return "<h3 style='color:red; text-align:center; margin-top:20px;'>Error: Session not found. Please search again.</h3>"

    try:
        # 1. Predict Data
        predict_main(session.stock, datetime.today().strftime('%Y-%m-%d')) 
        
        # 2. Check if file exists and is not empty
        if not os.path.exists('temp.csv') or os.path.getsize('temp.csv') == 0:
            return "<h3 style='color:orange; text-align:center; margin-top:20px;'>Error: Data not generated for this stock. Try another stock.</h3>"

        df = pd.read_csv('temp.csv', low_memory=False)
        if df.empty:
            return "<h3 style='color:orange; text-align:center; margin-top:20px;'>Error: Generated data is empty.</h3>"

        df = df.loc[:, ~df.columns.duplicated()]
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        df = df.dropna(subset=['Date'])
        
        last_date = df['Date'].max()
        if timeframe == "1D":
            start_date = last_date - pd.Timedelta(days=2)
        elif timeframe == "1W":
            start_date = last_date - pd.Timedelta(days=7)
        elif timeframe == "1Y":
            start_date = last_date - pd.Timedelta(days=365)
        elif timeframe == "5Y":
            start_date = last_date - pd.Timedelta(days=365*5)
        else:
            start_date = last_date - pd.Timedelta(days=30)
            
        df = df[df['Date'] >= start_date]

        # 3. Create Candlestick Charts
        trace_observed = go.Candlestick(
            x=df[df['predicted'] == 0]['Date'],
            open=df[df['predicted'] == 0]['Open'],
            high=df[df['predicted'] == 0]['High'],
            low=df[df['predicted'] == 0]['Low'],
            close=df[df['predicted'] == 0]['Close'],
            name='Historical',
            increasing_line_color='#22c55e', # Green
            decreasing_line_color='#ef4444'  # Red
        )

        trace_predicted = go.Candlestick(
            x=df[df['predicted'] == 1]['Date'],
            open=df[df['predicted'] == 1]['Open'],
            high=df[df['predicted'] == 1]['High'],
            low=df[df['predicted'] == 1]['Low'],
            close=df[df['predicted'] == 1]['Close'],
            name='Predicted',
            increasing_line_color='#3b82f6', # Blue
            decreasing_line_color='#8b5cf6'  # Purple
        )

        fig = go.Figure(data=[trace_observed, trace_predicted])
        
        # 4. Update Layout for Mobile & Web
        fig.update_layout(
            title=f'{session.stock} Price ({timeframe})',
            autosize=True,
            height=400,
            margin=dict(l=30, r=20, t=40, b=30),
            xaxis_rangeslider_visible=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        
        html = fig.to_html(full_html=True, config={'responsive': True, 'displayModeBar': False})
        return html

    except Exception as e:
        return f"<h3 style='color:red; text-align:center;'>Error: {str(e)}</h3>"

@app.route('/recommendation', methods=['GET'])
def get_recommendation():
    session_id = request.args.get("session_id")
    session = session_manager.get_session(session_id)
    if not session:
         return jsonify({"error": "No session found."}), 400
    intermediate_result = recommend(session.stock)
    session.citations = intermediate_result[0]
    result = intermediate_result[1]
    return jsonify({"sentiment": session.sentiment, "result": result.model_dump(by_alias=True)})

@app.route('/output_text', methods=['GET'])
def get_output_text():
    session_id = request.args.get("session_id")
    session = session_manager.get_session(session_id)
    if not session:
         return jsonify({"error": "No session found."}), 400
    target_date = datetime.today().strftime('%Y-%m-%d')
    adjusted_price, weight_distribution = weighted_main(session.stock, target_date, session.news_analysis)
    adjusted_price = round(adjusted_price, 2)
    result = get_insights_from_groq(session.user_query, session.sentiment, session.news_analysis, session.stock, adjusted_price, weight_distribution)
    return jsonify(result)

# ==========================================
# NAYA ENDPOINT: LIVE MARKET DATA KE LIYE
# ==========================================
@app.route('/market_overview', methods=['GET'])
def get_market_overview():
    try:
        indices_data = [
            {"name": "NIFTY 50", "ticker": "^NSEI"},
            {"name": "SENSEX", "ticker": "^BSESN"},
            {"name": "BANK NIFTY", "ticker": "^NSEBANK"}
        ]
        stocks_data = [
            {"symbol": "HDFCBANK", "name": "HDFC Bank", "ticker": "HDFCBANK.NS"},
            {"symbol": "TCS", "name": "Tata Consultancy", "ticker": "TCS.NS"},
            {"symbol": "RELIANCE", "name": "Reliance Ind.", "ticker": "RELIANCE.NS"},
            {"symbol": "WIPRO", "name": "Wipro Ltd.", "ticker": "WIPRO.NS"}
        ]

        # Fetch Live Indices Data
        for idx in indices_data:
            try:
                t = yf.Ticker(idx["ticker"])
                info = t.fast_info
                price = info.get("lastPrice", 0) or 0
                prev = info.get("previousClose", price) or price
                change = ((price - prev) / prev * 100) if prev else 0
                idx["value"] = f"{price:,.2f}"
                idx["change"] = f"{change:+.2f}%"
                idx["up"] = bool(change >= 0)
            except Exception:
                idx["value"] = "N/A"
                idx["change"] = "N/A"
                idx["up"] = False

        # Fetch Live Stocks Data
        for stk in stocks_data:
            try:
                t = yf.Ticker(stk["ticker"])
                info = t.fast_info
                price = info.get("lastPrice", 0) or 0
                prev = info.get("previousClose", price) or price
                change = ((price - prev) / prev * 100) if prev else 0
                stk["price"] = f"{price:,.2f}"
                stk["change"] = f"{change:+.2f}%"
                stk["up"] = bool(change >= 0)
            except Exception:
                stk["price"] = "N/A"
                stk["change"] = "N/A"
                stk["up"] = False

        return jsonify({"indices": indices_data, "stocks": stocks_data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)