"""
Test cases for Data Preprocessor
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.data import DataPreprocessor


class TestDataPreprocessor(unittest.TestCase):
    """Test cases for DataPreprocessor class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.preprocessor = DataPreprocessor(scaler_type="minmax")
        
        # Create sample data
        dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
        np.random.seed(42)
        
        self.sample_data = pd.DataFrame({
            'Date': dates,
            'Open': 100 + np.random.randn(100) * 5,
            'High': 105 + np.random.randn(100) * 5,
            'Low': 95 + np.random.randn(100) * 5,
            'Close': 100 + np.random.randn(100) * 5,
            'Volume': np.random.randint(1000000, 5000000, 100)
        })
        
        # Ensure price consistency
        self.sample_data['High'] = np.maximum(
            self.sample_data['High'], 
            self.sample_data[['Open', 'Close']].max(axis=1)
        )
        self.sample_data['Low'] = np.minimum(
            self.sample_data['Low'], 
            self.sample_data[['Open', 'Close']].min(axis=1)
        )
    
    def test_initialization(self):
        """Test preprocessor initialization"""
        self.assertEqual(self.preprocessor.scaler_type, "minmax")
        self.assertIsNotNone(self.preprocessor.scaler)
        self.assertEqual(self.preprocessor.target_column, "Close")
    
    def test_clean_data(self):
        """Test data cleaning"""
        # Add some missing values
        dirty_data = self.sample_data.copy()
        dirty_data.loc[5:10, 'Volume'] = np.nan
        
        cleaned_data = self.preprocessor.clean_data(dirty_data)
        
        # Check if missing values are handled
        self.assertFalse(cleaned_data.isnull().any().any())
        
        # Check if data is sorted by date
        self.assertTrue(cleaned_data['Date'].is_monotonic_increasing)
    
    def test_add_basic_features(self):
        """Test basic feature addition"""
        featured_data = self.preprocessor.add_basic_features(self.sample_data)
        
        # Check if new features are added
        expected_features = [
            'Price_Change', 'Price_Change_Pct', 'HL_Spread', 'HL_Spread_Pct',
            'MA_5', 'MA_10', 'MA_20', 'MA_50', 'Volume_MA_10', 'Volume_Ratio'
        ]
        
        for feature in expected_features:
            self.assertIn(feature, featured_data.columns)
        
        # Check if data length is reduced due to rolling windows
        self.assertLess(len(featured_data), len(self.sample_data))
    
    def test_scale_features(self):
        """Test feature scaling"""
        # Add features first
        featured_data = self.preprocessor.add_basic_features(self.sample_data)
        
        # Scale features
        scaled_data = self.preprocessor.scale_features(featured_data, fit=True)
        
        # Check if numerical columns are scaled (should be between 0 and 1 for minmax)
        numerical_cols = scaled_data.select_dtypes(include=[np.number]).columns
        numerical_cols = [col for col in numerical_cols if col not in ['Date', 'Symbol']]
        
        for col in numerical_cols:
            self.assertGreaterEqual(scaled_data[col].min(), 0)
            self.assertLessEqual(scaled_data[col].max(), 1)
    
    def test_create_sequences(self):
        """Test sequence creation for LSTM"""
        # Prepare data
        featured_data = self.preprocessor.add_basic_features(self.sample_data)
        scaled_data = self.preprocessor.scale_features(featured_data, fit=True)
        
        # Create sequences
        sequence_length = 10
        X, y = self.preprocessor.create_sequences(scaled_data, sequence_length)
        
        # Check sequence shapes
        expected_sequences = len(scaled_data) - sequence_length
        self.assertEqual(X.shape[0], expected_sequences)
        self.assertEqual(X.shape[1], sequence_length)
        self.assertEqual(y.shape[0], expected_sequences)
        
        # Check if X has correct number of features
        feature_cols = [col for col in scaled_data.select_dtypes(include=[np.number]).columns 
                       if col != self.preprocessor.target_column]
        self.assertEqual(X.shape[2], len(feature_cols))
    
    def test_split_data(self):
        """Test data splitting"""
        # Prepare data
        featured_data = self.preprocessor.add_basic_features(self.sample_data)
        scaled_data = self.preprocessor.scale_features(featured_data, fit=True)
        X, y = self.preprocessor.create_sequences(scaled_data, sequence_length=10)
        
        # Split data
        X_train, X_val, X_test, y_train, y_val, y_test = self.preprocessor.split_data(
            X, y, test_size=0.2, validation_size=0.2
        )
        
        # Check split ratios
        total_samples = len(X)
        expected_test = int(total_samples * 0.2)
        expected_val = int((total_samples - expected_test) * 0.2)
        expected_train = total_samples - expected_test - expected_val
        
        self.assertEqual(len(X_test), expected_test)
        self.assertEqual(len(X_val), expected_val)
        self.assertEqual(len(X_train), expected_train)
    
    def test_prepare_for_training(self):
        """Test complete training preparation pipeline"""
        prepared_data = self.preprocessor.prepare_for_training(
            self.sample_data, sequence_length=10, test_size=0.2, validation_size=0.2
        )
        
        # Check if all required keys are present
        required_keys = [
            'X_train', 'X_val', 'X_test', 'y_train', 'y_val', 'y_test', 
            'metadata', 'processed_data'
        ]
        
        for key in required_keys:
            self.assertIn(key, prepared_data)
        
        # Check shapes
        self.assertEqual(len(prepared_data['X_train']), len(prepared_data['y_train']))
        self.assertEqual(len(prepared_data['X_val']), len(prepared_data['y_val']))
        self.assertEqual(len(prepared_data['X_test']), len(prepared_data['y_test']))
        
        # Check metadata
        self.assertIn('feature_columns', prepared_data['metadata'])
        self.assertIn('target_column', prepared_data['metadata'])
        self.assertIn('sequence_length', prepared_data['metadata'])


if __name__ == '__main__':
    unittest.main()
