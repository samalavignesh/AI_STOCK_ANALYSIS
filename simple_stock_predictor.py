#!/usr/bin/env python3
"""
Simple Stock Predictor - Minimal Working Version
This version works without complex dependencies
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class SimpleStockPredictor:
    """Simple stock prediction without ML dependencies"""
    
    def __init__(self):
        print("🚀 Simple Stock Predictor Initialized!")
        print("📊 This version uses basic statistical methods")
    
    def get_stock_data(self, symbol, period="1y"):
        """Get stock data"""
        print(f"📈 Fetching data for {symbol}...")
        
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            
            if data.empty:
                print(f"❌ No data found for {symbol}")
                return None
                
            print(f"✅ Retrieved {len(data)} days of data")
            return data
            
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None
    
    def simple_moving_average(self, data, window=20):
        """Calculate simple moving average"""
        return data['Close'].rolling(window=window).mean()
    
    def simple_prediction(self, data, days=5):
        """Simple prediction based on recent trends"""
        if len(data) < 20:
            return None
            
        # Calculate moving averages
        ma_5 = self.simple_moving_average(data, 5)
        ma_10 = self.simple_moving_average(data, 10)
        ma_20 = self.simple_moving_average(data, 20)
        
        # Recent trend
        recent_prices = data['Close'].tail(10)
        avg_price = recent_prices.mean()
        latest_price = data['Close'].iloc[-1]
        
        # Simple prediction logic
        if ma_5.iloc[-1] > ma_20.iloc[-1]:
            trend = "UPWARD 📈"
            prediction = latest_price * 1.02  # 2% increase
        elif ma_5.iloc[-1] < ma_20.iloc[-1]:
            trend = "DOWNWARD 📉"
            prediction = latest_price * 0.98  # 2% decrease
        else:
            trend = "SIDEWAYS ➡️"
            prediction = latest_price * 1.005  # 0.5% change
            
        return {
            'current_price': latest_price,
            'prediction': prediction,
            'trend': trend,
            'ma_5': ma_5.iloc[-1],
            'ma_10': ma_10.iloc[-1],
            'ma_20': ma_20.iloc[-1],
            'avg_price': avg_price
        }
    
    def analyze_stock(self, symbol):
        """Complete stock analysis"""
        print(f"\n🔍 Analyzing {symbol}...")
        
        # Get data
        data = self.get_stock_data(symbol)
        if data is None:
            return
            
        # Basic prediction
        prediction = self.simple_prediction(data)
        if prediction is None:
            return
            
        # Display results
        print(f"\n📊 {symbol} Analysis Results:")
        print(f"💰 Current Price: ₹{prediction['current_price']:.2f}")
        print(f"🎯 5-Day Prediction: ₹{prediction['prediction']:.2f}")
        print(f"📈 Trend: {prediction['trend']}")
        print(f"📊 5-day MA: ₹{prediction['ma_5']:.2f}")
        print(f"📊 20-day MA: ₹{prediction['ma_20']:.2f}")
        
        # Calculate expected change
        change = prediction['prediction'] - prediction['current_price']
        change_pct = (change / prediction['current_price']) * 100
        print(f"📈 Expected Change: {change:+.2f} ({change_pct:+.2f}%)")
        
        return prediction

def main():
    """Main function"""
    print("🎯 Simple NSE Stock Predictor")
    print("=" * 50)
    
    predictor = SimpleStockPredictor()
    
    # Popular NSE stocks
    stocks = ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS']
    
    while True:
        print("\n📋 Available Stocks:")
        for i, stock in enumerate(stocks, 1):
            print(f"{i}. {stock}")
        
        try:
            choice = input(f"\n🎯 Enter stock number (1-{len(stocks)}) or 'quit': ").strip()
            
            if choice.lower() == 'quit':
                print("👋 Goodbye!")
                break
                
            if choice.isdigit() and 1 <= int(choice) <= len(stocks):
                symbol = stocks[int(choice) - 1]
                predictor.analyze_stock(symbol)
            else:
                print("❌ Invalid choice!")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
