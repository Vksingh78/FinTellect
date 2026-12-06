# FinTellect

**A Reproducible Sentiment-Augmented Stock Forecasting Framework using FinBERT-LSTM and Dynamic Fusion**

FinTellect predicts Nifty50 stock prices by combining historical price data (LSTM) with real-time news sentiment (FinBERT). A Dynamic Fusion algorithm joins both results, and the Groq LLM turns them into a simple Buy / Hold / Sell insight. It runs as a React web app and as an Android app (Capacitor).

> Minor Project (CAP7131), Master of Computer Applications, Manipal University Jaipur
> **Research paper: in progress** (not published yet).

## Features
- 7-day price forecasting for 46 Nifty50 stocks using an LSTM network
- News sentiment (Bullish / Bearish / Neutral) using FinBERT
- Dynamic Fusion: sentiment weight depends on FinBERT confidence (max 50%)
- AI investment summary using the Groq API (`openai/gpt-oss-120b`)
- Groww-style dashboard with interactive candlestick charts (1D, 1W, 1M, 1Y, 5Y)
- Web app and Android APK (Capacitor)

## Tech Stack
| Layer | Technology |
|---|---|
| Front-end | React.js, Vite, Tailwind CSS, Plotly.js |
| Back-end | Python, Flask |
| Machine Learning | TensorFlow / Keras (LSTM), HuggingFace Transformers (FinBERT) |
| LLM | Groq API |
| Data | yfinance (prices), NewsAPI (news), local CSV files |
| Mobile | Capacitor (Android) |

## Architecture
1. **Presentation layer:** React web app and Capacitor Android app
2. **Application layer:** Flask REST API (`/query`, `/sentiment`, `/graphs`, `/recommendation`)
3. **ML engine and external APIs:** LSTM, FinBERT, Yahoo Finance, NewsAPI, Groq

### Actual vs Predicted Price
Blue line = actual price, red line = model prediction.

<table>
  <tr>
    <td align="center"><img src="docs/results/TCS_Result.png" width="100%"><br><b>TCS</b> (R² = 0.9249)</td>
    <td align="center"><img src="docs/results/INFY_Result.png" width="100%"><br><b>INFY</b> (R² = 0.9105)</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/results/HDFCBANK_Result.png" width="100%"><br><b>HDFCBANK</b> (R² = 0.8392)</td>
    <td align="center"><img src="docs/results/ICICIBANK_Result.png" width="100%"><br><b>ICICIBANK</b> (R² = 0.8610)</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/results/SBIN_Result.png" width="100%"><br><b>SBIN</b> (R² = 0.8250)</td>
    <td align="center"><img src="docs/results/RELIANCE_Result.png" width="100%"><br><b>RELIANCE</b> (R² = 0.9312)</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/results/ITC_Result.png" width="100%"><br><b>ITC</b> (R² = 0.9010)</td>
    <td align="center"><img src="docs/results/HINDUNILVR_Result.png" width="100%"><br><b>HINDUNILVR</b> (R² = 0.9150)</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/results/MARUTI_Result.png" width="100%"><br><b>MARUTI</b> (R² = 0.8450)</td>
    <td align="center"><img src="docs/results/BAJFINANCE_Result.png" width="100%"><br><b>BAJFINANCE</b> (R² = 0.8900)</td>
  </tr>
</table>

The predicted line follows the actual trend in all 10 stocks. A few stocks show a small steady offset (TCS and RELIANCE slightly above, ICICIBANK, HDFCBANK and ITC slightly below the actual price).


## Results (LSTM, 10 Nifty50 stocks)
| Stock | Sector | MAPE (%) | R² |
|---|---|---|---|
| TCS | IT | 3.89 | 0.9249 |
| INFY | IT | 4.12 | 0.9105 |
| HDFCBANK | Banking | 4.45 | 0.8392 |
| ICICIBANK | Banking | 3.95 | 0.8610 |
| SBIN | Banking | 4.80 | 0.8250 |
| RELIANCE | Energy | 2.45 | 0.9312 |
| ITC | FMCG | 3.50 | 0.9010 |
| HINDUNILVR | FMCG | 3.10 | 0.9150 |
| MARUTI | Auto | 4.20 | 0.8450 |
| BAJFINANCE | Finance | 3.80 | 0.8900 |

## Getting Started

### Requirements
- Python 3.10+ and pip
- Node.js 18+ and npm
- Android Studio (only for the Android app)

### 1. Clone
```bash
git clone https://github.com/Vksingh78/FinTellect.git
cd FinTellect
```

### 2. Set API keys
Copy `.env.example` to `.env` and add your own keys (free keys from [NewsAPI](https://newsapi.org/) and [Groq](https://console.groq.com/)). Never commit your `.env` file.

### 3. Run the backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r ../requirements.txt
python app.py
```
The API runs on `http://127.0.0.1:5000`.

### 4. Run the frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Android app (optional)
```bash
cd frontend
npm run build
npx cap sync android
npx cap open android
adb reverse tcp:5000 tcp:5000
```

## Limitations
- Free API tiers of NewsAPI and Groq have rate limits
- Backend runs locally (cloud deployment pending)
- LSTM models are trained up to a fixed date and do not retrain automatically
- Trained only on 46 Nifty50 stocks

## Future Scope
- Deploy the backend on AWS
- Real-time streaming with Apache Kafka
- US stocks (NASDAQ) and cryptocurrency support
- Automated model retraining

## Team
- **Vivek Singh** (2502030116): Backend (Flask), LSTM and FinBERT training, Groq LLM integration
- **Himank Goyal** (2502030135): Frontend (React, Tailwind), UI/UX, Android APK (Capacitor), report

**Guide:** Dr. Keshab Kumar Gaurav, Department of Computer Applications, Manipal University Jaipur

## Disclaimer
FinTellect is an academic prototype. It is not a licensed financial advisory tool. Predictions can be wrong, so do not use them as the only basis for investment decisions.
