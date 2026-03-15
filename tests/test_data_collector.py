"""
Test cases for NSE Data Collector
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.data import NSEDataCollector


class TestNSEDataCollector(unittest.TestCase):
    """Test cases for NSEDataCollector class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.collector = NSEDataCollector(cache_dir="test_data")
    
    def test_initialization(self):
        """Test collector initialization"""
        self.assertIsNotNone(self.collector.cache_dir)
        self.assertIsNotNone(self.collector.nse_stocks)
        self.assertIsInstance(self.collector.nse_stocks, dict)
    
    def test_get_stock_data_valid_symbol(self):
        """Test getting stock data for valid symbol"""
        # Test with a popular NSE stock
        data = self.collector.get_stock_data('RELIANCE.NS', period='1mo')
        
        # Check if data is returned
        if not data.empty:
            self.assertIn('Date', data.columns)
            self.assertIn('Open', data.columns)
            self.assertIn('High', data.columns)
            self.assertIn('Low', data.columns)
            self.assertIn('Close', data.columns)
            self.assertIn('Volume', data.columns)
            self.assertIn('Symbol', data.columns)
            
            # Check data types
            self.assertTrue(pd.api.types.is_datetime64_any_dtype(data['Date']))
            self.assertTrue(pd.api.types.is_numeric_dtype(data['Open']))
            self.assertTrue(pd.api.types.is_numeric_dtype(data['Close']))
            self.assertTrue(pd.api.types.is_numeric_dtype(data['Volume']))
    
    def test_get_stock_data_invalid_symbol(self):
        """Test getting stock data for invalid symbol"""
        data = self.collector.get_stock_data('INVALID.NS', period='1mo')
        self.assertTrue(data.empty)
    
    def test_validate_data(self):
        """Test data validation"""
        # Create valid test data
        valid_data = pd.DataFrame({
            'Date': pd.date_range(start='2023-01-01', periods=10),
            'Open': [100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            'High': [102, 103, 104, 105, 106, 107, 108, 109, 110, 111],
            'Low': [99, 100, 101, 102, 103, 104, 105, 106, 107, 108],
            'Close': [101, 102, 103, 104, 105, 106, 107, 108, 109, 110],
            'Volume': [1000000] * 10
        })
        
        self.assertTrue(self.collector.validate_data(valid_data))
        
        # Test invalid data (High < Low)
        invalid_data = valid_data.copy()
        invalid_data.loc[0, 'High'] = 98  # Make High < Low
        
        self.assertFalse(self.collector.validate_data(invalid_data))
    
    def test_get_stock_info(self):
        """Test getting stock information"""
        info = self.collector.get_stock_info('RELIANCE.NS')
        
        if info:  # Only test if data is available
            self.assertIsInstance(info, dict)
            self.assertIn('symbol', info)
            self.assertIn('shortName', info)


if __name__ == '__main__':
    unittest.main()
