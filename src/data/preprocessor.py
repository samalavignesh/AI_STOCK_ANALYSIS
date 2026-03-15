"""
Data Preprocessor for Stock Prediction
Handles data cleaning, normalization, and preparation for ML models
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.model_selection import train_test_split
from typing import Tuple, List, Optional, Dict
import logging
from datetime import datetime, timedelta


class DataPreprocessor:
    """Preprocesses stock data for machine learning models"""
    
    def __init__(self, scaler_type: str = "minmax"):
        """
        Initialize the preprocessor
        
        Args:
            scaler_type: Type of scaler ('minmax', 'standard', 'robust')
        """
        self.scaler_type = scaler_type
        self.scaler = None
        self.feature_columns = []
        self.target_column = "Close"
        self.logger = logging.getLogger(__name__)
        
        # Initialize scaler based on type
        if scaler_type == "minmax":
            self.scaler = MinMaxScaler(feature_range=(0, 1))
        elif scaler_type == "standard":
            self.scaler = StandardScaler()
        elif scaler_type == "robust":
            from sklearn.preprocessing import RobustScaler
            self.scaler = RobustScaler()
        else:
            raise ValueError(f"Unsupported scaler type: {scaler_type}")
    
    def clean_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the raw stock data
        
        Args:
            data: Raw stock data
            
        Returns:
            Cleaned DataFrame
        """
        # Make a copy to avoid modifying original data
        cleaned_data = data.copy()
        
        # Sort by date
        if 'Date' in cleaned_data.columns:
            cleaned_data = cleaned_data.sort_values('Date')
            cleaned_data.reset_index(drop=True, inplace=True)
        
        # Handle missing values
        numeric_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
        
        # Forward fill for missing values (common in stock data)
        cleaned_data[numeric_columns] = cleaned_data[numeric_columns].fillna(method='ffill')
        
        # Backward fill for any remaining missing values
        cleaned_data[numeric_columns] = cleaned_data[numeric_columns].fillna(method='bfill')
        
        # Remove any remaining rows with NaN values
        cleaned_data = cleaned_data.dropna(subset=numeric_columns)
        
        # Remove outliers using IQR method
        for col in ['Open', 'High', 'Low', 'Close']:
            Q1 = cleaned_data[col].quantile(0.25)
            Q3 = cleaned_data[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            # Cap outliers instead of removing them
            cleaned_data[col] = cleaned_data[col].clip(lower_bound, upper_bound)
        
        # Validate data consistency
        cleaned_data = self._validate_price_consistency(cleaned_data)
        
        self.logger.info(f"Data cleaned. Shape: {cleaned_data.shape}")
        return cleaned_data
    
    def _validate_price_consistency(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Validate price consistency (High >= Low, etc.)
        
        Args:
            data: DataFrame to validate
            
        Returns:
            Validated DataFrame
        """
        # Ensure High >= Low
        invalid_high_low = data['High'] < data['Low']
        if invalid_high_low.any():
            self.logger.warning(f"Found {invalid_high_low.sum()} rows where High < Low")
            # Swap High and Low for invalid rows
            data.loc[invalid_high_low, ['High', 'Low']] = data.loc[invalid_high_low, ['Low', 'High']].values
        
        # Ensure Close is between High and Low
        invalid_close = (data['Close'] > data['High']) | (data['Close'] < data['Low'])
        if invalid_close.any():
            self.logger.warning(f"Found {invalid_close.sum()} rows where Close is outside High-Low range")
            # Set Close to the average of High and Low for invalid rows
            data.loc[invalid_close, 'Close'] = (data.loc[invalid_close, 'High'] + data.loc[invalid_close, 'Low']) / 2
        
        # Ensure Open is between High and Low
        invalid_open = (data['Open'] > data['High']) | (data['Open'] < data['Low'])
        if invalid_open.any():
            self.logger.warning(f"Found {invalid_open.sum()} rows where Open is outside High-Low range")
            # Set Open to previous day's Close if available, otherwise average of High and Low
            data.loc[invalid_open, 'Open'] = data.loc[invalid_open, 'Close']
        
        return data
    
    def add_basic_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Add basic technical features
        
        Args:
            data: Input DataFrame
            
        Returns:
            DataFrame with additional features
        """
        feature_data = data.copy()
        
        # Price changes
        feature_data['Price_Change'] = feature_data['Close'] - feature_data['Open']
        feature_data['Price_Change_Pct'] = (feature_data['Price_Change'] / feature_data['Open']) * 100
        
        # High-Low spread
        feature_data['HL_Spread'] = feature_data['High'] - feature_data['Low']
        feature_data['HL_Spread_Pct'] = (feature_data['HL_Spread'] / feature_data['Low']) * 100
        
        # Moving averages
        for period in [5, 10, 20, 50]:
            feature_data[f'MA_{period}'] = feature_data['Close'].rolling(window=period).mean()
            feature_data[f'MA_{period}_Pct'] = (feature_data['Close'] / feature_data[f'MA_{period}'] - 1) * 100
        
        # Volume moving average
        feature_data['Volume_MA_10'] = feature_data['Volume'].rolling(window=10).mean()
        feature_data['Volume_Ratio'] = feature_data['Volume'] / feature_data['Volume_MA_10']
        
        # Price momentum
        for period in [1, 5, 10]:
            feature_data[f'Momentum_{period}'] = feature_data['Close'].pct_change(period)
        
        # Volatility (rolling standard deviation)
        feature_data['Volatility_10'] = feature_data['Close'].rolling(window=10).std()
        feature_data['Volatility_20'] = feature_data['Close'].rolling(window=20).std()
        
        # Remove rows with NaN values created by rolling windows
        feature_data = feature_data.dropna()
        
        self.logger.info(f"Added basic features. Shape: {feature_data.shape}")
        return feature_data
    
    def scale_features(self, data: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """
        Scale numerical features
        
        Args:
            data: Input DataFrame
            fit: Whether to fit the scaler (True for training, False for inference)
            
        Returns:
            Scaled DataFrame
        """
        # Select numerical columns (exclude Date, Symbol)
        numerical_columns = data.select_dtypes(include=[np.number]).columns.tolist()
        numerical_columns = [col for col in numerical_columns if col not in ['Date', 'Symbol']]
        
        if not numerical_columns:
            self.logger.warning("No numerical columns found for scaling")
            return data
        
        scaled_data = data.copy()
        
        if fit:
            # Fit and transform
            scaled_data[numerical_columns] = self.scaler.fit_transform(data[numerical_columns])
            self.feature_columns = numerical_columns
        else:
            # Only transform
            scaled_data[numerical_columns] = self.scaler.transform(data[numerical_columns])
        
        self.logger.info(f"Scaled {len(numerical_columns)} features")
        return scaled_data
    
    def create_sequences(self, data: pd.DataFrame, sequence_length: int = 60, 
                        target_column: str = "Close") -> Tuple[np.ndarray, np.ndarray]:
        """
        Create sequences for LSTM training
        
        Args:
            data: Input DataFrame
            sequence_length: Length of input sequences
            target_column: Column to predict
            
        Returns:
            Tuple of (X, y) arrays
        """
        # Get feature columns (exclude target)
        feature_cols = [col for col in data.select_dtypes(include=[np.number]).columns 
                       if col != target_column]
        
        # Convert to numpy array
        features = data[feature_cols].values
        targets = data[target_column].values
        
        X, y = [], []
        
        for i in range(sequence_length, len(data)):
            X.append(features[i-sequence_length:i])
            y.append(targets[i])
        
        X = np.array(X)
        y = np.array(y)
        
        self.logger.info(f"Created sequences. X shape: {X.shape}, y shape: {y.shape}")
        return X, y
    
    def split_data(self, X: np.ndarray, y: np.ndarray, 
                   test_size: float = 0.2, validation_size: float = 0.2) -> Tuple[np.ndarray, ...]:
        """
        Split data into train, validation, and test sets
        
        Args:
            X: Feature sequences
            y: Target values
            test_size: Proportion of data for testing
            validation_size: Proportion of training data for validation
            
        Returns:
            Tuple of (X_train, X_val, X_test, y_train, y_val, y_test)
        """
        # First split: separate test set
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, shuffle=False
        )
        
        # Second split: separate train and validation from remaining data
        val_size_adjusted = validation_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size_adjusted, random_state=42, shuffle=False
        )
        
        self.logger.info(f"Data split - Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def prepare_for_training(self, data: pd.DataFrame, sequence_length: int = 60,
                           test_size: float = 0.2, validation_size: float = 0.2) -> Dict:
        """
        Complete pipeline to prepare data for training
        
        Args:
            data: Raw stock data
            sequence_length: Length of input sequences
            test_size: Proportion of data for testing
            validation_size: Proportion of training data for validation
            
        Returns:
            Dictionary containing all prepared data and metadata
        """
        # Clean data
        cleaned_data = self.clean_data(data)
        
        # Add features
        featured_data = self.add_basic_features(cleaned_data)
        
        # Scale features
        scaled_data = self.scale_features(featured_data, fit=True)
        
        # Create sequences
        X, y = self.create_sequences(scaled_data, sequence_length)
        
        # Split data
        X_train, X_val, X_test, y_train, y_val, y_test = self.split_data(
            X, y, test_size, validation_size
        )
        
        # Prepare metadata
        metadata = {
            'feature_columns': self.feature_columns,
            'target_column': self.target_column,
            'sequence_length': sequence_length,
            'scaler': self.scaler,
            'data_shape': {
                'original': data.shape,
                'cleaned': cleaned_data.shape,
                'featured': featured_data.shape,
                'scaled': scaled_data.shape
            }
        }
        
        return {
            'X_train': X_train,
            'X_val': X_val,
            'X_test': X_test,
            'y_train': y_train,
            'y_val': y_val,
            'y_test': y_test,
            'metadata': metadata,
            'processed_data': scaled_data
        }
    
    def inverse_transform_predictions(self, predictions: np.ndarray) -> np.ndarray:
        """
        Inverse transform scaled predictions back to original scale
        
        Args:
            predictions: Scaled predictions
            
        Returns:
            Predictions in original scale
        """
        if self.scaler is None:
            raise ValueError("Scaler not fitted. Call prepare_for_training first.")
        
        # Create a dummy array with the same shape as training data
        # with predictions in the target column position
        dummy_array = np.zeros((len(predictions), len(self.feature_columns)))
        
        # Find the index of the target column
        target_idx = self.feature_columns.index(self.target_column)
        dummy_array[:, target_idx] = predictions.flatten()
        
        # Inverse transform
        original_scale = self.scaler.inverse_transform(dummy_array)
        
        # Return only the target column
        return original_scale[:, target_idx]


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Create sample data
    dates = pd.date_range(start='2020-01-01', end='2023-12-31', freq='D')
    np.random.seed(42)
    
    sample_data = pd.DataFrame({
        'Date': dates,
        'Open': 100 + np.random.randn(len(dates)) * 10,
        'High': 105 + np.random.randn(len(dates)) * 10,
        'Low': 95 + np.random.randn(len(dates)) * 10,
        'Close': 100 + np.random.randn(len(dates)) * 10,
        'Volume': np.random.randint(1000000, 5000000, len(dates))
    })
    
    # Ensure price consistency
    sample_data['High'] = np.maximum(sample_data['High'], sample_data[['Open', 'Close']].max(axis=1))
    sample_data['Low'] = np.minimum(sample_data['Low'], sample_data[['Open', 'Close']].min(axis=1))
    
    preprocessor = DataPreprocessor(scaler_type="minmax")
    
    # Prepare data for training
    prepared_data = preprocessor.prepare_for_training(sample_data, sequence_length=30)
    
    print(f"Training data shape: {prepared_data['X_train'].shape}")
    print(f"Validation data shape: {prepared_data['X_val'].shape}")
    print(f"Test data shape: {prepared_data['X_test'].shape}")
