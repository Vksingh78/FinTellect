import os
import pandas as pd
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import mean_squared_error, mean_absolute_error, mean_absolute_percentage_error, r2_score

# --- CONFIGURATION ---
# 10 Stocks covering different sectors (IT, Banking, Energy, FMCG, Auto)
STOCK_SYMBOLS = [
    "TCS", "INFY",               # IT Sector
    "HDFCBANK", "ICICIBANK", "SBIN", # Banking Sector
    "RELIANCE",                  # Energy Sector
    "ITC", "HINDUNILVR",         # FMCG Sector
    "MARUTI",                    # Auto Sector
    "BAJFINANCE"                 # Finance Sector
]

FILE_PATH = "lstm_models/NIFTY50_cleaned.csv"
MODEL_DIR = "lstm_models/models"

# Graph ka style
plt.style.use('seaborn-v0_8-darkgrid')

def evaluate_multiple_stocks():
    print(f"Total stocks to evaluate: {len(STOCK_SYMBOLS)}")
    
    for STOCK_SYMBOL in STOCK_SYMBOLS:
        print(f"\n=============================================")
        print(f"📊 Evaluating Model for {STOCK_SYMBOL}...")
        print(f"=============================================")
        
        try:
            # 1. Load Data
            df = pd.read_csv(FILE_PATH, parse_dates=['Date'], low_memory=False)
            df = df.loc[:, ~df.columns.duplicated()]
            stock_df = df[df['Symbol'] == STOCK_SYMBOL].sort_values(by='Date')
            
            if stock_df.empty:
                print(f"❌ Data not found for {STOCK_SYMBOL}. Skipping...")
                continue

            # 2. Load Model & Scaler
            model_path = f"{MODEL_DIR}/{STOCK_SYMBOL}_lstm_model.h5"
            scaler_path = f"{MODEL_DIR}/{STOCK_SYMBOL}_scaler.pkl"
            
            if not (os.path.exists(model_path) and os.path.exists(scaler_path)):
                print(f"❌ Model files not found for {STOCK_SYMBOL}. Skipping...")
                continue

            model = tf.keras.models.load_model(model_path)
            scaler = joblib.load(scaler_path)
            
            data = stock_df[['Close']].values
            
            # 3. Train-Test Split (80% Train, 20% Test)
            train_size = int(len(data) * 0.80)
            scaled_data = scaler.transform(data)
            scaled_test = scaled_data[train_size:]
            
            # 4. Create 60-Day Sequences
            seq_length = 60
            X_test, y_test = [], []
            
            for i in range(seq_length, len(scaled_test)):
                X_test.append(scaled_test[i-seq_length:i])
                y_test.append(scaled_test[i])
                
            X_test, y_test = np.array(X_test), np.array(y_test)
            X_test = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1))
            
            # 5. Predict and Inverse Transform
            predictions = model.predict(X_test, verbose=0)
            predictions = scaler.inverse_transform(predictions)
            y_test_actual = scaler.inverse_transform(y_test)
            
            # 6. Calculate Metrics
            rmse = np.sqrt(mean_squared_error(y_test_actual, predictions))
            mae = mean_absolute_error(y_test_actual, predictions)
            mape = mean_absolute_percentage_error(y_test_actual, predictions) * 100
            r2 = r2_score(y_test_actual, predictions)
            
            print(f"✅ Accuracy Metrics for {STOCK_SYMBOL}:")
            print(f"   - RMSE: {rmse:.2f}")
            print(f"   - MAE:  {mae:.2f}")
            print(f"   - MAPE: {mape:.2f}%")
            print(f"   - R2 Score: {r2:.4f}")

            # 7. Plotting (Actual vs Predicted)
            test_dates = stock_df['Date'].values[train_size + seq_length:]
            
            plt.figure(figsize=(10, 5))
            plt.plot(test_dates, y_test_actual, color='blue', label='Actual Price', linewidth=1.5)
            plt.plot(test_dates, predictions, color='red', label='Predicted Price', linewidth=1.5)
            
            plt.title(f'{STOCK_SYMBOL}: Actual vs Predicted Price', fontsize=14, fontweight='bold')
            plt.xlabel('Date')
            plt.ylabel('Price (INR)')
            plt.legend()
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Save Graph
            output_file = f"{STOCK_SYMBOL}_Result.png"
            plt.savefig(output_file, dpi=300)
            print(f"📈 Graph saved as: {output_file}")
            
            plt.close() 
            
        except Exception as e:
            print(f"❌ Error processing {STOCK_SYMBOL}: {e}")

    print("\n🎉 All 10 stock evaluations completed! Check the 'Backend' folder for images.")

if __name__ == "__main__":
    evaluate_multiple_stocks()