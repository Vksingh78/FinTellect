def main(stock_name: str):
    return [
        {"title": f"{stock_name} on Yahoo Finance", "url": f"https://finance.yahoo.com/quote/{stock_name}.NS", "snippet": f"Live stock price for {stock_name}."},
        {"title": f"{stock_name} on NSE India", "url": f"https://www.nseindia.com/get-quotes/equity?symbol={stock_name}", "snippet": f"Official NSE page for {stock_name}."}
    ]
