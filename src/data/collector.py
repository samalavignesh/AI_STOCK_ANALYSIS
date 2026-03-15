"""
NSE Stock Data Collector
Handles fetching historical stock data from Yahoo Finance for NSE stocks
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import os

class NSEDataCollector:
    """Collects stock data for NSE listed companies"""
    
    def __init__(self, cache_dir: str = "data/raw"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # Popular NSE stocks with their Yahoo Finance symbols
        self.nse_stocks = {
            'RELIANCE': 'RELIANCE.NS',
            'TCS': 'TCS.NS',
            'HDFCBANK': 'HDFCBANK.NS',
            'INFY': 'INFY.NS',
            'ICICIBANK': 'ICICIBANK.NS',
            'HINDUNILVR': 'HINDUNILVR.NS',
            'SBIN': 'SBIN.NS',
            'BHARTIARTL': 'BHARTIARTL.NS',
            'KOTAKBANK': 'KOTAKBANK.NS',
            'LT': 'LT.NS',
            'ITC': 'ITC.NS',
            'AXISBANK': 'AXISBANK.NS',
            'DMART': 'DMART.NS',
            'ASIANPAINT': 'ASIANPAINT.NS',
            'MARUTI': 'MARUTI.NS'
        }
    
    def get_stock_data(self, symbol: str, period: str = "5y", 
                      start_date: Optional[str] = None, 
                      end_date: Optional[str] = None) -> pd.DataFrame:
        """
        Fetch historical stock data for a given symbol
        
        Args:
            symbol: Yahoo Finance symbol (e.g., 'RELIANCE.NS')
            period: Data period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            
        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            
            if start_date and end_date:
                data = ticker.history(start=start_date, end=end_date)
            else:
                data = ticker.history(period=period)
            
            if data.empty:
                self.logger.warning(f"No data found for symbol: {symbol}")
                return pd.DataFrame()
            
            # Reset index to make Date a column
            data.reset_index(inplace=True)
            
            # Convert Date column to datetime if it's not already
            if 'Date' in data.columns:
                data['Date'] = pd.to_datetime(data['Date'])
            
            # Add symbol column
            data['Symbol'] = symbol.replace('.NS', '')
            
            self.logger.info(f"Successfully fetched {len(data)} records for {symbol}")
            return data
            
        except Exception as e:
            self.logger.error(f"Error fetching data for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def get_multiple_stocks(self, symbols: List[str], period: str = "5y") -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple stocks
        
        Args:
            symbols: List of Yahoo Finance symbols
            period: Data period
            
        Returns:
            Dictionary with symbol as key and DataFrame as value
        """
        all_data = {}
        
        for symbol in symbols:
            self.logger.info(f"Fetching data for {symbol}...")
            data = self.get_stock_data(symbol, period)
            if not data.empty:
                all_data[symbol] = data
        
        return all_data
    
    def get_nse_index_data(self, period: str = "5y") -> pd.DataFrame:
        """Get NSE index data (NIFTY 50)"""
        return self.get_stock_data("^NSEI", period)
    
    def save_data(self, data: pd.DataFrame, symbol: str, data_type: str = "historical") -> str:
        """
        Save data to CSV file
        
        Args:
            data: DataFrame to save
            symbol: Stock symbol
            data_type: Type of data (historical, processed, etc.)
            
        Returns:
            Path to saved file
        """
        filename = f"{symbol}_{data_type}_{datetime.now().strftime('%Y%m%d')}.csv"
        filepath = os.path.join(self.cache_dir, filename)
        
        data.to_csv(filepath, index=False)
        self.logger.info(f"Data saved to {filepath}")
        
        return filepath
    
    def load_cached_data(self, symbol: str, data_type: str = "historical") -> Optional[pd.DataFrame]:
        """
        Load cached data if available
        
        Args:
            symbol: Stock symbol
            data_type: Type of data
            
        Returns:
            DataFrame if cached data exists, None otherwise
        """
        pattern = f"{symbol}_{data_type}_*.csv"
        matching_files = [f for f in os.listdir(self.cache_dir) if f.startswith(f"{symbol}_{data_type}_")]
        
        if matching_files:
            # Get the most recent file
            latest_file = sorted(matching_files)[-1]
            filepath = os.path.join(self.cache_dir, latest_file)
            
            try:
                data = pd.read_csv(filepath)
                data['Date'] = pd.to_datetime(data['Date'])
                self.logger.info(f"Loaded cached data from {filepath}")
                return data
            except Exception as e:
                self.logger.error(f"Error loading cached data: {str(e)}")
        
        return None
    
    def get_stock_info(self, symbol: str) -> Dict:
        """Get detailed stock information"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Filter relevant information
            relevant_info = {
                'symbol': info.get('symbol', ''),
                'shortName': info.get('shortName', ''),
                'longName': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'marketCap': info.get('marketCap', 0),
                'trailingPE': info.get('trailingPE', 0),
                'forwardPE': info.get('forwardPE', 0),
                'dividendYield': info.get('dividendYield', 0),
                'beta': info.get('beta', 0),
                'volume': info.get('volume', 0),
                'averageVolume': info.get('averageVolume', 0),
                'fiftyTwoWeekHigh': info.get('fiftyTwoWeekHigh', 0),
                'fiftyTwoWeekLow': info.get('fiftyTwoWeekLow', 0),
            }
            
            return relevant_info
            
        except Exception as e:
            self.logger.error(f"Error fetching stock info for {symbol}: {str(e)}")
            return {}
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """
        Validate the fetched data
        
        Args:
            data: DataFrame to validate
            
        Returns:
            True if valid, False otherwise
        """
        if data.empty:
            return False
        
        required_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        missing_columns = [col for col in required_columns if col not in data.columns]
        
        if missing_columns:
            self.logger.error(f"Missing required columns: {missing_columns}")
            return False
        
        # Check for null values in critical columns
        critical_columns = ['Open', 'High', 'Low', 'Close']
        if data[critical_columns].isnull().any().any():
            self.logger.warning("Null values found in critical price columns")
        
        # Check for negative values in price columns
        if (data[critical_columns] < 0).any().any():
            self.logger.error("Negative values found in price columns")
            return False
        
        return True


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    collector = NSEDataCollector()
    
    # Get data for a single stock
    reliance_data = collector.get_stock_data('RELIANCE.NS', period='1y')
    print(f"Reliance data shape: {reliance_data.shape}")
    
    # Get data for multiple stocks
    symbols = ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS']
    multiple_data = collector.get_multiple_stocks(symbols, period='6mo')
    
    for symbol, data in multiple_data.items():
        print(f"{symbol}: {data.shape}")
    
    # Save data
    if not reliance_data.empty:
        collector.save_data(reliance_data, 'RELIANCE')
