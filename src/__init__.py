"""
Stock AI Predictor - A production-ready Python project for NSE stock prediction
"""

__version__ = "1.0.0"
__author__ = "Stock AI Team"
__description__ = "Production-ready NSE stock prediction with LSTM and Ensemble models"

from .data import NSEDataCollector, DataPreprocessor, FeatureEngineer
from .models import LSTMStockPredictor, BidirectionalLSTMStockPredictor, EnsemblePredictor
from .utils import ConfigManager, setup_logger, calculate_metrics
from .visualization import StockPlotter, ReportGenerator

__all__ = [
    'NSEDataCollector',
    'DataPreprocessor', 
    'FeatureEngineer',
    'LSTMStockPredictor',
    'BidirectionalLSTMStockPredictor',
    'EnsemblePredictor',
    'ConfigManager',
    'setup_logger',
    'calculate_metrics',
    'StockPlotter',
    'ReportGenerator'
]
