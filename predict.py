#!/usr/bin/env python3
"""
Prediction script for stock price forecasting
"""

import os
import sys
import argparse
import logging
import yaml
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data import NSEDataCollector, DataPreprocessor, FeatureEngineer
from src.models import LSTMStockPredictor, BidirectionalLSTMStockPredictor, EnsemblePredictor


def setup_logging(log_level: str = "INFO"):
    """Setup logging configuration"""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f"logs/prediction_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
            logging.StreamHandler()
        ]
    )


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    try:
        with open(config_path, 'r') as file:
            config = yaml.safe_load(file)
        return config
    except Exception as e:
        logging.error(f"Error loading config: {e}")
        return {}


def load_model_and_preprocessor(model_type: str, config: dict):
    """Load trained model and preprocessor"""
    
    if model_type == 'lstm':
        # Load preprocessor
        import joblib
        preprocessor = joblib.load(config['prediction']['preprocessor_path'])
        
        # Load LSTM model
        if config['model']['type'] == 'bidirectional':
            model = BidirectionalLSTMStockPredictor(
                sequence_length=config['model']['sequence_length'],
                n_features=len(preprocessor.feature_columns)
            )
        else:
            model = LSTMStockPredictor(
                sequence_length=config['model']['sequence_length'],
                n_features=len(preprocessor.feature_columns)
            )
        
        model.load_model(config['prediction']['model_path'])
        
    elif model_type == 'ensemble':
        # Load ensemble model
        model = EnsemblePredictor()
        model.load_models(config['prediction']['ensemble_path'])
        
        # Load preprocessor
        import joblib
        preprocessor = joblib.load(config['prediction']['preprocessor_path'])
    
    else:
        raise ValueError(f"Unsupported model type: {model_type}")
    
    return model, preprocessor


def prepare_prediction_data(symbol: str, preprocessor: DataPreprocessor, 
                          config: dict) -> tuple:
    """Prepare data for prediction"""
    logging.info(f"Preparing prediction data for {symbol}...")
    
    # Initialize data collector
    collector = NSEDataCollector(cache_dir=config['data']['cache_dir'])
    
    # Get latest data
    data = collector.get_stock_data(symbol, period=config['prediction']['data_period'])
    
    if data.empty:
        raise ValueError(f"No data available for {symbol}")
    
    logging.info(f"Loaded {len(data)} records for {symbol}")
    
    # Initialize feature engineer
    engineer = FeatureEngineer()
    
    # Create features (same as training)
    if config['features']['use_technical_indicators']:
        data = engineer.create_technical_indicators(data)
    
    if config['features']['use_custom_features']:
        data = engineer.create_custom_features(data)
    
    if config['features']['use_lag_features']:
        data = engineer.create_lag_features(data, lags=config['features']['lag_periods'])
    
    if config['features']['use_rolling_features']:
        data = engineer.create_rolling_features(data, windows=config['features']['rolling_windows'])
    
    # Clean data
    data = preprocessor.clean_data(data)
    
    # Scale features
    data = preprocessor.scale_features(data, fit=False)
    
    # Get the last sequence for prediction
    sequence_length = config['model']['sequence_length']
    if len(data) < sequence_length:
        raise ValueError(f"Not enough data for prediction. Need {sequence_length} records, have {len(data)}")
    
    # Get the last sequence
    last_sequence_data = data.tail(sequence_length)
    
    # Create sequence for prediction
    feature_cols = [col for col in data.select_dtypes(include=[np.number]).columns 
                    if col != preprocessor.target_column]
    
    last_sequence = last_sequence_data[feature_cols].values
    
    # Get actual recent prices for comparison
    recent_prices = data['Close'].tail(10).values
    
    return last_sequence, recent_prices, data


def make_predictions(model, preprocessor, last_sequence, n_days: int, config: dict):
    """Make predictions for future days"""
    
    if isinstance(model, (LSTMStockPredictor, BidirectionalLSTMStockPredictor)):
        # LSTM model prediction
        predictions_scaled = model.predict_next_days(last_sequence, n_days)
        
        # Inverse transform to get actual prices
        predictions = preprocessor.inverse_transform_predictions(predictions_scaled.reshape(-1, 1))
        
    elif isinstance(model, EnsemblePredictor):
        # Ensemble model prediction
        predictions = []
        current_sequence = last_sequence.copy()
        
        for _ in range(n_days):
            # Make prediction
            pred = model.predict(current_sequence[np.newaxis, :, :])
            predictions.append(pred[0])
            
            # Update sequence (simplified approach)
            current_sequence = np.roll(current_sequence, -1, axis=0)
            current_sequence[-1, 0] = pred[0]  # Update first feature with prediction
        
        predictions = np.array(predictions)
        
        # Inverse transform
        predictions = preprocessor.inverse_transform_predictions(predictions.reshape(-1, 1))
    
    return predictions


def create_prediction_report(symbol: str, predictions: np.ndarray, recent_prices: np.ndarray,
                           model_type: str, config: dict) -> dict:
    """Create a detailed prediction report"""
    
    # Generate future dates
    last_date = pd.Timestamp.now().date()
    future_dates = [last_date + timedelta(days=i+1) for i in range(len(predictions))]
    
    # Calculate basic statistics
    last_price = recent_prices[-1]
    price_changes = predictions - last_price
    price_change_pct = (price_changes / last_price) * 100
    
    report = {
        'symbol': symbol,
        'model_type': model_type,
        'prediction_date': datetime.now().isoformat(),
        'last_known_price': float(last_price),
        'predictions': {
            'dates': [date.isoformat() for date in future_dates],
            'prices': [float(pred) for pred in predictions],
            'price_changes': [float(change) for change in price_changes],
            'price_change_percentages': [float(pct) for pct in price_change_pct]
        },
        'statistics': {
            'mean_predicted_price': float(np.mean(predictions)),
            'min_predicted_price': float(np.min(predictions)),
            'max_predicted_price': float(np.max(predictions)),
            'price_volatility': float(np.std(predictions)),
            'overall_trend': 'upward' if predictions[-1] > last_price else 'downward',
            'total_expected_change': float(predictions[-1] - last_price),
            'total_expected_change_pct': float(((predictions[-1] - last_price) / last_price) * 100)
        },
        'recent_performance': {
            'last_5_days_avg': float(np.mean(recent_prices[-5:])),
            'last_10_days_avg': float(np.mean(recent_prices[-10:])),
            'price_trend_5_days': 'upward' if recent_prices[-1] > recent_prices[-5] else 'downward'
        }
    }
    
    return report


def save_predictions(report: dict, save_path: str):
    """Save prediction report"""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'w') as f:
        yaml.dump(report, f, default_flow_style=False)
    
    logging.info(f"Prediction report saved to {save_path}")


def print_prediction_summary(report: dict):
    """Print a summary of predictions"""
    print("\n" + "="*60)
    print("STOCK PRICE PREDICTION REPORT")
    print("="*60)
    print(f"Symbol: {report['symbol']}")
    print(f"Model: {report['model_type']}")
    print(f"Last Known Price: ₹{report['last_known_price']:.2f}")
    print(f"Prediction Date: {report['prediction_date'][:19]}")
    
    print(f"\nPredictions for Next {len(report['predictions']['prices'])} Days:")
    print("-" * 60)
    for i, (date, price, change, change_pct) in enumerate(zip(
        report['predictions']['dates'],
        report['predictions']['prices'],
        report['predictions']['price_changes'],
        report['predictions']['price_change_percentages']
    )):
        arrow = "↑" if change > 0 else "↓" if change < 0 else "→"
        print(f"Day {i+1} ({date[:10]}): ₹{price:.2f} ({arrow} {change:+.2f}, {change_pct:+.2f}%)")
    
    print(f"\nSummary Statistics:")
    print("-" * 60)
    print(f"Average Predicted Price: ₹{report['statistics']['mean_predicted_price']:.2f}")
    print(f"Price Range: ₹{report['statistics']['min_predicted_price']:.2f} - ₹{report['statistics']['max_predicted_price']:.2f}")
    print(f"Expected Volatility: ₹{report['statistics']['price_volatility']:.2f}")
    print(f"Overall Trend: {report['statistics']['overall_trend']}")
    print(f"Total Expected Change: {report['statistics']['total_expected_change']:+.2f} ({report['statistics']['total_expected_change_pct']:+.2f}%)")
    
    print(f"\nRecent Performance:")
    print("-" * 60)
    print(f"Last 5 Days Average: ₹{report['recent_performance']['last_5_days_avg']:.2f}")
    print(f"Last 10 Days Average: ₹{report['recent_performance']['last_10_days_avg']:.2f}")
    print(f"5-Day Trend: {report['recent_performance']['price_trend_5_days']}")
    
    print("="*60)


def main():
    parser = argparse.ArgumentParser(description='Predict stock prices')
    parser.add_argument('--config', type=str, default='configs/training_config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--symbol', type=str, required=True,
                       help='Stock symbol (e.g., RELIANCE.NS)')
    parser.add_argument('--model-type', type=str, choices=['lstm', 'ensemble'],
                       default='lstm', help='Type of model to use')
    parser.add_argument('--days', type=int, default=5,
                       help='Number of days to predict')
    parser.add_argument('--log-level', type=str, choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level')
    parser.add_argument('--save-report', action='store_true',
                       help='Save prediction report to file')
    
    args = parser.parse_args()
    
    # Setup logging
    os.makedirs('logs', exist_ok=True)
    setup_logging(args.log_level)
    
    # Load configuration
    config = load_config(args.config)
    if not config:
        logging.error("No configuration loaded")
        return
    
    logging.info(f"Starting prediction for {args.symbol} using {args.model_type} model")
    
    try:
        # Load model and preprocessor
        model, preprocessor = load_model_and_preprocessor(args.model_type, config)
        
        # Prepare data for prediction
        last_sequence, recent_prices, data = prepare_prediction_data(
            args.symbol, preprocessor, config
        )
        
        # Make predictions
        predictions = make_predictions(model, preprocessor, last_sequence, args.days, config)
        
        # Create report
        report = create_prediction_report(
            args.symbol, predictions, recent_prices, args.model_type, config
        )
        
        # Print summary
        print_prediction_summary(report)
        
        # Save report if requested
        if args.save_report:
            report_path = f"results/prediction_{args.symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
            save_predictions(report, report_path)
            print(f"\nDetailed report saved to: {report_path}")
        
        logging.info("Prediction completed successfully")
        
    except Exception as e:
        logging.error(f"Error during prediction: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
