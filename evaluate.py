#!/usr/bin/env python3
"""
Evaluation script for stock prediction models
"""

import os
import sys
import argparse
import logging
import yaml
from datetime import datetime
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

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
            logging.FileHandler(f"logs/evaluation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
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
        preprocessor = joblib.load(config['evaluation']['preprocessor_path'])
        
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
        
        model.load_model(config['evaluation']['model_path'])
        
    elif model_type == 'ensemble':
        # Load ensemble model
        model = EnsemblePredictor()
        model.load_models(config['evaluation']['ensemble_path'])
        
        # Load preprocessor
        import joblib
        preprocessor = joblib.load(config['evaluation']['preprocessor_path'])
    
    else:
        raise ValueError(f"Unsupported model type: {model_type}")
    
    return model, preprocessor


def prepare_evaluation_data(symbol: str, preprocessor: DataPreprocessor, 
                           config: dict) -> tuple:
    """Prepare data for evaluation"""
    logging.info(f"Preparing evaluation data for {symbol}...")
    
    # Initialize data collector
    collector = NSEDataCollector(cache_dir=config['data']['cache_dir'])
    
    # Get evaluation data
    data = collector.get_stock_data(symbol, period=config['evaluation']['period'])
    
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
    
    # Prepare data for evaluation
    prepared_data = preprocessor.prepare_for_training(
        data,
        sequence_length=config['model']['sequence_length'],
        test_size=config['evaluation']['test_size'],
        validation_size=0.0  # No validation needed for evaluation
    )
    
    # Use test set for evaluation
    X_eval = prepared_data['X_test']
    y_eval = prepared_data['y_test']
    
    # Get corresponding dates
    eval_dates = data['Date'].tail(len(X_eval) + config['model']['sequence_length']).values
    eval_dates = eval_dates[config['model']['sequence_length']:]  # Remove sequence length dates
    
    return X_eval, y_eval, eval_dates, prepared_data['processed_data']


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Calculate evaluation metrics"""
    
    # Basic metrics
    mse = np.mean((y_true - y_pred) ** 2)
    mae = np.mean(np.abs(y_true - y_pred))
    rmse = np.sqrt(mse)
    
    # MAPE (Mean Absolute Percentage Error)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    
    # R-squared
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    
    # Directional accuracy
    true_direction = np.diff(y_true) > 0
    pred_direction = np.diff(y_pred) > 0
    directional_accuracy = np.mean(true_direction == pred_direction) * 100
    
    # Max error
    max_error = np.max(np.abs(y_true - y_pred))
    
    # Theil's U statistic
    theil_u = np.sqrt(np.mean(((y_pred - y_true) / y_true) ** 2)) / \
              np.sqrt(np.mean(((y_true - np.mean(y_true)) / y_true) ** 2))
    
    return {
        'mse': mse,
        'mae': mae,
        'rmse': rmse,
        'mape': mape,
        'r2': r2,
        'directional_accuracy': directional_accuracy,
        'max_error': max_error,
        'theil_u': theil_u
    }


def plot_predictions(y_true: np.ndarray, y_pred: np.ndarray, dates: np.ndarray,
                   symbol: str, model_type: str, save_path: str = None):
    """Plot predictions vs actual values"""
    
    plt.figure(figsize=(15, 8))
    
    # Plot actual values
    plt.plot(dates, y_true, label='Actual', color='blue', linewidth=2, alpha=0.7)
    
    # Plot predicted values
    plt.plot(dates, y_pred, label='Predicted', color='red', linewidth=2, alpha=0.7)
    
    plt.title(f'{symbol} Stock Price Prediction - {model_type.upper()} Model', fontsize=16)
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Price (₹)', fontsize=12)
    plt.legend(fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    # Format y-axis to show currency
    plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x:.0f}'))
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logging.info(f"Prediction plot saved to {save_path}")
    
    plt.show()


def plot_residuals(y_true: np.ndarray, y_pred: np.ndarray, dates: np.ndarray,
                   symbol: str, model_type: str, save_path: str = None):
    """Plot residuals analysis"""
    
    residuals = y_true - y_pred
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    
    # Residuals over time
    ax1.plot(dates, residuals, color='green', alpha=0.7)
    ax1.axhline(y=0, color='red', linestyle='--')
    ax1.set_title('Residuals Over Time')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Residual')
    ax1.grid(True, alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
    
    # Histogram of residuals
    ax2.hist(residuals, bins=50, color='skyblue', alpha=0.7, edgecolor='black')
    ax2.set_title('Distribution of Residuals')
    ax2.set_xlabel('Residual')
    ax2.set_ylabel('Frequency')
    ax2.grid(True, alpha=0.3)
    
    # Q-Q plot
    from scipy import stats
    stats.probplot(residuals, dist="norm", plot=ax3)
    ax3.set_title('Q-Q Plot')
    ax3.grid(True, alpha=0.3)
    
    # Residuals vs predicted values
    ax4.scatter(y_pred, residuals, alpha=0.5, color='purple')
    ax4.axhline(y=0, color='red', linestyle='--')
    ax4.set_title('Residuals vs Predicted Values')
    ax4.set_xlabel('Predicted Values')
    ax4.set_ylabel('Residuals')
    ax4.grid(True, alpha=0.3)
    
    plt.suptitle(f'{symbol} - Residual Analysis ({model_type.upper()})', fontsize=16)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logging.info(f"Residuals plot saved to {save_path}")
    
    plt.show()


def create_evaluation_report(symbol: str, metrics: dict, model_type: str,
                           config: dict) -> dict:
    """Create comprehensive evaluation report"""
    
    report = {
        'symbol': symbol,
        'model_type': model_type,
        'evaluation_date': datetime.now().isoformat(),
        'metrics': metrics,
        'model_performance': {
            'excellent': metrics['r2'] > 0.9 and metrics['mape'] < 5,
            'good': metrics['r2'] > 0.7 and metrics['mape'] < 10,
            'moderate': metrics['r2'] > 0.5 and metrics['mape'] < 20,
            'poor': metrics['r2'] <= 0.5 or metrics['mape'] >= 20
        },
        'interpretation': {
            'r2_meaning': f"The model explains {metrics['r2']*100:.1f}% of the variance in stock prices",
            'mape_meaning': f"On average, predictions are off by {metrics['mape']:.2f}%",
            'directional_accuracy': f"The model correctly predicts price direction {metrics['directional_accuracy']:.1f}% of the time",
            'volatility_capture': f"Theil's U of {metrics['theil_u']:.3f} indicates {'good' if metrics['theil_u'] < 0.5 else 'moderate' if metrics['theil_u'] < 1 else 'poor'} volatility capture"
        }
    }
    
    return report


def save_evaluation_report(report: dict, save_path: str):
    """Save evaluation report"""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'w') as f:
        yaml.dump(report, f, default_flow_style=False)
    
    logging.info(f"Evaluation report saved to {save_path}")


def print_evaluation_summary(report: dict):
    """Print evaluation summary"""
    print("\n" + "="*60)
    print("MODEL EVALUATION REPORT")
    print("="*60)
    print(f"Symbol: {report['symbol']}")
    print(f"Model: {report['model_type'].upper()}")
    print(f"Evaluation Date: {report['evaluation_date'][:19]}")
    
    print(f"\nPerformance Metrics:")
    print("-" * 60)
    print(f"R² Score: {report['metrics']['r2']:.4f}")
    print(f"RMSE: ₹{report['metrics']['rmse']:.2f}")
    print(f"MAE: ₹{report['metrics']['mae']:.2f}")
    print(f"MAPE: {report['metrics']['mape']:.2f}%")
    print(f"Directional Accuracy: {report['metrics']['directional_accuracy']:.2f}%")
    print(f"Max Error: ₹{report['metrics']['max_error']:.2f}")
    print(f"Theil's U: {report['metrics']['theil_u']:.4f}")
    
    print(f"\nPerformance Assessment:")
    print("-" * 60)
    performance = report['model_performance']
    for level, is_true in performance.items():
        if is_true and level != 'excellent':
            print(f"Model Performance: {level.title()}")
            break
    elif performance['excellent']:
        print("Model Performance: Excellent")
    
    print(f"\nInterpretation:")
    print("-" * 60)
    for key, value in report['interpretation'].items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("="*60)


def main():
    parser = argparse.ArgumentParser(description='Evaluate stock prediction models')
    parser.add_argument('--config', type=str, default='configs/training_config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--symbol', type=str, required=True,
                       help='Stock symbol (e.g., RELIANCE.NS)')
    parser.add_argument('--model-type', type=str, choices=['lstm', 'ensemble'],
                       default='lstm', help='Type of model to evaluate')
    parser.add_argument('--period', type=str, default='6mo',
                       help='Data period for evaluation')
    parser.add_argument('--test-size', type=float, default=0.2,
                       help='Proportion of data for testing')
    parser.add_argument('--log-level', type=str, choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level')
    parser.add_argument('--save-plots', action='store_true',
                       help='Save evaluation plots')
    parser.add_argument('--save-report', action='store_true',
                       help='Save evaluation report')
    
    args = parser.parse_args()
    
    # Setup logging
    os.makedirs('logs', exist_ok=True)
    setup_logging(args.log_level)
    
    # Load configuration
    config = load_config(args.config)
    if not config:
        logging.error("No configuration loaded")
        return
    
    # Update config with command line arguments
    config['evaluation']['period'] = args.period
    config['evaluation']['test_size'] = args.test_size
    
    logging.info(f"Starting evaluation for {args.symbol} using {args.model_type} model")
    
    try:
        # Load model and preprocessor
        model, preprocessor = load_model_and_preprocessor(args.model_type, config)
        
        # Prepare evaluation data
        X_eval, y_eval, eval_dates, processed_data = prepare_evaluation_data(
            args.symbol, preprocessor, config
        )
        
        # Make predictions
        logging.info("Making predictions...")
        predictions = model.predict(X_eval)
        
        # Inverse transform to get actual prices
        if hasattr(preprocessor, 'inverse_transform_predictions'):
            predictions = preprocessor.inverse_transform_predictions(predictions.reshape(-1, 1))
            y_eval_actual = preprocessor.inverse_transform_predictions(y_eval.reshape(-1, 1))
        else:
            predictions = predictions.flatten()
            y_eval_actual = y_eval.flatten()
        
        # Calculate metrics
        metrics = calculate_metrics(y_eval_actual, predictions)
        
        # Create evaluation report
        report = create_evaluation_report(args.symbol, metrics, args.model_type, config)
        
        # Print summary
        print_evaluation_summary(report)
        
        # Plot results
        if args.save_plots:
            os.makedirs('results/plots', exist_ok=True)
            plot_predictions(
                y_eval_actual, predictions, eval_dates, args.symbol, args.model_type,
                save_path=f"results/plots/{args.symbol}_{args.model_type}_predictions.png"
            )
            
            plot_residuals(
                y_eval_actual, predictions, eval_dates, args.symbol, args.model_type,
                save_path=f"results/plots/{args.symbol}_{args.model_type}_residuals.png"
            )
        else:
            plot_predictions(y_eval_actual, predictions, eval_dates, args.symbol, args.model_type)
            plot_residuals(y_eval_actual, predictions, eval_dates, args.symbol, args.model_type)
        
        # Save report if requested
        if args.save_report:
            report_path = f"results/evaluation_{args.symbol}_{args.model_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
            save_evaluation_report(report, report_path)
            print(f"\nDetailed report saved to: {report_path}")
        
        logging.info("Evaluation completed successfully")
        
    except Exception as e:
        logging.error(f"Error during evaluation: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
