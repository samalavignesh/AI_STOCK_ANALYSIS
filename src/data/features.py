"""
Feature Engineering for Stock Prediction
Creates advanced technical indicators and features for better model performance
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import logging
from ta import add_all_ta_features
from ta.utils import dropna


class FeatureEngineer:
    """Advanced feature engineering for stock prediction"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.feature_names = []
    
    def create_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Create comprehensive technical indicators using ta library
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with technical indicators added
        """
        try:
            # Add all technical analysis features
            data_with_ta = add_all_ta_features(
                data, open="Open", high="High", low="Low", close="Close", volume="Volume"
            )
            
            # Drop rows with NaN values created by indicators
            data_with_ta = dropna(data_with_ta)
            
            self.logger.info(f"Added technical indicators. Shape: {data_with_ta.shape}")
            return data_with_ta
            
        except Exception as e:
            self.logger.error(f"Error creating technical indicators: {str(e)}")
            return data
    
    def create_custom_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Create custom features for better prediction
        
        Args:
            data: Input DataFrame
            
        Returns:
            DataFrame with custom features added
        """
        feature_data = data.copy()
        
        # Price-based features
        feature_data = self._create_price_features(feature_data)
        
        # Volume-based features
        feature_data = self._create_volume_features(feature_data)
        
        # Volatility features
        feature_data = self._create_volatility_features(feature_data)
        
        # Momentum features
        feature_data = self._create_momentum_features(feature_data)
        
        # Pattern features
        feature_data = self._create_pattern_features(feature_data)
        
        # Time-based features
        feature_data = self._create_time_features(feature_data)
        
        self.logger.info(f"Added custom features. Shape: {feature_data.shape}")
        return feature_data
    
    def _create_price_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create price-based features"""
        
        # Price ratios
        data['Open_Close_Ratio'] = data['Open'] / data['Close']
        data['High_Low_Ratio'] = data['High'] / data['Low']
        data['Close_High_Ratio'] = data['Close'] / data['High']
        data['Close_Low_Ratio'] = data['Close'] / data['Low']
        
        # Price position within daily range
        data['Price_Position'] = (data['Close'] - data['Low']) / (data['High'] - data['Low'])
        
        # Daily return
        data['Daily_Return'] = data['Close'].pct_change()
        
        # Log returns
        data['Log_Return'] = np.log(data['Close'] / data['Close'].shift(1))
        
        # Cumulative returns
        data['Cumulative_Return'] = (1 + data['Daily_Return']).cumprod() - 1
        
        # Drawdown
        data['Drawdown'] = data['Cumulative_Return'] - data['Cumulative_Return'].cummax()
        
        return data
    
    def _create_volume_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create volume-based features"""
        
        # Volume price trend
        data['VPT'] = (data['Volume'] * np.sign(data['Daily_Return'])).cumsum()
        
        # Volume weighted average price (VWAP)
        data['VWAP'] = (data['Volume'] * (data['High'] + data['Low'] + data['Close']) / 3).cumsum() / data['Volume'].cumsum()
        
        # Price-volume trend
        data['PVT'] = (data['Daily_Return'] * data['Volume']).cumsum()
        
        # Volume moving averages
        for period in [5, 10, 20]:
            data[f'Volume_MA_{period}'] = data['Volume'].rolling(window=period).mean()
            data[f'Volume_Ratio_{period}'] = data['Volume'] / data[f'Volume_MA_{period}']
        
        # On-balance volume
        data['OBV'] = (np.sign(data['Daily_Return']) * data['Volume']).cumsum()
        
        # Volume rate of change
        for period in [5, 10]:
            data[f'Volume_ROC_{period}'] = data['Volume'].pct_change(period)
        
        return data
    
    def _create_volatility_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create volatility-based features"""
        
        # Price volatility (rolling standard deviation)
        for period in [5, 10, 20, 30]:
            data[f'Volatility_{period}'] = data['Close'].rolling(window=period).std()
            data[f'Volatility_Pct_{period}'] = data[f'Volatility_{period}'] / data['Close'].rolling(window=period).mean()
        
        # Average true range (ATR)
        data['TR1'] = data['High'] - data['Low']
        data['TR2'] = abs(data['High'] - data['Close'].shift(1))
        data['TR3'] = abs(data['Low'] - data['Close'].shift(1))
        data['True_Range'] = data[['TR1', 'TR2', 'TR3']].max(axis=1)
        
        for period in [14, 20]:
            data[f'ATR_{period}'] = data['True_Range'].rolling(window=period).mean()
            data[f'ATR_Ratio_{period}'] = data[f'ATR_{period}'] / data['Close']
        
        # Historical volatility
        for period in [20, 30]:
            data[f'Hist_Vol_{period}'] = data['Log_Return'].rolling(window=period).std() * np.sqrt(252)  # Annualized
        
        return data
    
    def _create_momentum_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create momentum-based features"""
        
        # Price momentum
        for period in [1, 3, 5, 10, 20]:
            data[f'Momentum_{period}'] = data['Close'].pct_change(period)
            data[f'Momentum_MA_{period}'] = data[f'Momentum_{period}'].rolling(window=5).mean()
        
        # Rate of change (ROC)
        for period in [5, 10, 20]:
            data[f'ROC_{period}'] = ((data['Close'] - data['Close'].shift(period)) / data['Close'].shift(period)) * 100
        
        # Relative strength index (RSI) - custom implementation
        for period in [14, 21]:
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            data[f'RSI_{period}'] = 100 - (100 / (1 + rs))
        
        # Stochastic oscillator
        for period in [14, 21]:
            data[f'Stoch_K_{period}'] = ((data['Close'] - data['Low'].rolling(window=period).min()) / 
                                         (data['High'].rolling(window=period).max() - data['Low'].rolling(window=period).min())) * 100
            data[f'Stoch_D_{period}'] = data[f'Stoch_K_{period}'].rolling(window=3).mean()
        
        # Williams %R
        for period in [14, 21]:
            data[f'Williams_R_{period}'] = ((data['High'].rolling(window=period).max() - data['Close']) / 
                                           (data['High'].rolling(window=period).max() - data['Low'].rolling(window=period).min())) * -100
        
        return data
    
    def _create_pattern_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create pattern recognition features"""
        
        # Gap detection
        data['Gap_Up'] = (data['Low'] > data['High'].shift(1)).astype(int)
        data['Gap_Down'] = (data['High'] < data['Low'].shift(1)).astype(int)
        
        # Doji pattern (open and close are very close)
        data['Doji'] = (abs(data['Open'] - data['Close']) / (data['High'] - data['Low']) < 0.1).astype(int)
        
        # Hammer pattern
        body = abs(data['Close'] - data['Open'])
        upper_shadow = data['High'] - data[['Open', 'Close']].max(axis=1)
        lower_shadow = data[['Open', 'Close']].min(axis=1) - data['Low']
        
        data['Hammer'] = ((lower_shadow > 2 * body) & (upper_shadow < 0.1 * body)).astype(int)
        
        # Engulfing patterns
        data['Bullish_Engulf'] = (
            (data['Close'].shift(1) < data['Open'].shift(1)) &  # Previous red candle
            (data['Close'] > data['Open']) &  # Current green candle
            (data['Open'] < data['Close'].shift(1)) &  # Current opens below previous close
            (data['Close'] > data['Open'].shift(1))  # Current closes above previous open
        ).astype(int)
        
        data['Bearish_Engulf'] = (
            (data['Close'].shift(1) > data['Open'].shift(1)) &  # Previous green candle
            (data['Close'] < data['Open']) &  # Current red candle
            (data['Open'] > data['Close'].shift(1)) &  # Current opens above previous close
            (data['Close'] < data['Open'].shift(1))  # Current closes below previous open
        ).astype(int)
        
        return data
    
    def _create_time_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create time-based features"""
        
        if 'Date' not in data.columns:
            return data
        
        # Ensure Date is datetime
        data['Date'] = pd.to_datetime(data['Date'])
        
        # Extract time components
        data['Day_of_Week'] = data['Date'].dt.dayofweek
        data['Day_of_Month'] = data['Date'].dt.day
        data['Month'] = data['Date'].dt.month
        data['Quarter'] = data['Date'].dt.quarter
        data['Week_of_Year'] = data['Date'].dt.isocalendar().week
        
        # Cyclical encoding for time features
        data['Day_of_Week_Sin'] = np.sin(2 * np.pi * data['Day_of_Week'] / 7)
        data['Day_of_Week_Cos'] = np.cos(2 * np.pi * data['Day_of_Week'] / 7)
        data['Month_Sin'] = np.sin(2 * np.pi * data['Month'] / 12)
        data['Month_Cos'] = np.cos(2 * np.pi * data['Month'] / 12)
        
        # Month-end and quarter-end flags
        data['Is_Month_End'] = (data['Date'].dt.is_month_end).astype(int)
        data['Is_Quarter_End'] = (data['Date'].dt.is_quarter_end).astype(int)
        
        return data
    
    def create_lag_features(self, data: pd.DataFrame, target_column: str = "Close", 
                           lags: List[int] = [1, 2, 3, 5, 10]) -> pd.DataFrame:
        """
        Create lagged features
        
        Args:
            data: Input DataFrame
            target_column: Column to create lags for
            lags: List of lag periods
            
        Returns:
            DataFrame with lag features added
        """
        lag_data = data.copy()
        
        for lag in lags:
            lag_data[f'{target_column}_Lag_{lag}'] = lag_data[target_column].shift(lag)
            
            # Create lagged returns
            lag_data[f'Return_Lag_{lag}'] = lag_data[target_column].pct_change(lag)
        
        return lag_data
    
    def create_rolling_features(self, data: pd.DataFrame, target_column: str = "Close",
                               windows: List[int] = [5, 10, 20, 30]) -> pd.DataFrame:
        """
        Create rolling window features
        
        Args:
            data: Input DataFrame
            target_column: Column to create rolling features for
            windows: List of window sizes
            
        Returns:
            DataFrame with rolling features added
        """
        rolling_data = data.copy()
        
        for window in windows:
            # Rolling statistics
            rolling_data[f'{target_column}_Rolling_Mean_{window}'] = rolling_data[target_column].rolling(window).mean()
            rolling_data[f'{target_column}_Rolling_Std_{window}'] = rolling_data[target_column].rolling(window).std()
            rolling_data[f'{target_column}_Rolling_Min_{window}'] = rolling_data[target_column].rolling(window).min()
            rolling_data[f'{target_column}_Rolling_Max_{window}'] = rolling_data[target_column].rolling(window).max()
            
            # Rolling quantiles
            rolling_data[f'{target_column}_Rolling_Q25_{window}'] = rolling_data[target_column].rolling(window).quantile(0.25)
            rolling_data[f'{target_column}_Rolling_Q75_{window}'] = rolling_data[target_column].rolling(window).quantile(0.75)
            
            # Rolling returns
            rolling_data[f'{target_column}_Rolling_Return_{window}'] = rolling_data[target_column].pct_change(window)
        
        return rolling_data
    
    def select_features(self, data: pd.DataFrame, target_column: str = "Close",
                       method: str = "correlation", threshold: float = 0.1) -> List[str]:
        """
        Feature selection based on correlation or importance
        
        Args:
            data: Input DataFrame
            target_column: Target column
            method: Selection method ('correlation', 'variance')
            threshold: Threshold for feature selection
            
        Returns:
            List of selected feature names
        """
        numeric_data = data.select_dtypes(include=[np.number])
        
        if method == "correlation":
            # Calculate correlation with target
            correlations = numeric_data.corrwith(numeric_data[target_column]).abs()
            selected_features = correlations[correlations > threshold].index.tolist()
            
        elif method == "variance":
            # Calculate variance
            variances = numeric_data.var()
            selected_features = variances[variances > threshold].index.tolist()
            
        else:
            raise ValueError(f"Unsupported selection method: {method}")
        
        # Remove target column from features
        if target_column in selected_features:
            selected_features.remove(target_column)
        
        self.feature_names = selected_features
        self.logger.info(f"Selected {len(selected_features)} features using {method} method")
        
        return selected_features
    
    def create_all_features(self, data: pd.DataFrame, target_column: str = "Close") -> pd.DataFrame:
        """
        Create all features in one pipeline
        
        Args:
            data: Input DataFrame
            target_column: Target column for prediction
            
        Returns:
            DataFrame with all features added
        """
        # Start with technical indicators
        featured_data = self.create_technical_indicators(data)
        
        # Add custom features
        featured_data = self.create_custom_features(featured_data)
        
        # Add lag features
        featured_data = self.create_lag_features(featured_data, target_column)
        
        # Add rolling features
        featured_data = self.create_rolling_features(featured_data, target_column)
        
        # Remove rows with NaN values
        featured_data = featured_data.dropna()
        
        self.logger.info(f"Created all features. Final shape: {featured_data.shape}")
        return featured_data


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
    
    engineer = FeatureEngineer()
    
    # Create all features
    featured_data = engineer.create_all_features(sample_data)
    
    print(f"Original data shape: {sample_data.shape}")
    print(f"Featured data shape: {featured_data.shape}")
    print(f"Number of features created: {featured_data.shape[1] - sample_data.shape[1]}")
    
    # Select important features
    selected_features = engineer.select_features(featured_data, method="correlation", threshold=0.05)
    print(f"Selected {len(selected_features)} features")
