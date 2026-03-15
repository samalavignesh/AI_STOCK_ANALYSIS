#!/usr/bin/env python3
"""
Training script for stock prediction models
"""

import os
import sys
import argparse
import logging
import yaml
from datetime import datetime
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
            logging.FileHandler(f"logs/training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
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


def prepare_data(config: dict) -> tuple:
    """Prepare data for training"""
    logging.info("Preparing data for training...")
    
    # Initialize data collector
    collector = NSEDataCollector(cache_dir=config['data']['cache_dir'])
    
    # Get stock data
    if config['data']['use_cached']:
        # Try to load cached data
        data = collector.load_cached_data(config['data']['symbol'])
        if data is None or data.empty:
            logging.info("No cached data found, fetching fresh data...")
            data = collector.get_stock_data(
                config['data']['symbol'],
                period=config['data']['period']
            )
            if not data.empty:
                collector.save_data(data, config['data']['symbol'])
    else:
        data = collector.get_stock_data(
            config['data']['symbol'],
            period=config['data']['period']
        )
        if not data.empty:
            collector.save_data(data, config['data']['symbol'])
    
    if data.empty:
        raise ValueError("No data available for training")
    
    logging.info(f"Loaded {len(data)} records for {config['data']['symbol']}")
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor(scaler_type=config['preprocessing']['scaler'])
    
    # Initialize feature engineer
    engineer = FeatureEngineer()
    
    # Create features
    if config['features']['use_technical_indicators']:
        data = engineer.create_technical_indicators(data)
    
    if config['features']['use_custom_features']:
        data = engineer.create_custom_features(data)
    
    if config['features']['use_lag_features']:
        data = engineer.create_lag_features(data, lags=config['features']['lag_periods'])
    
    if config['features']['use_rolling_features']:
        data = engineer.create_rolling_features(data, windows=config['features']['rolling_windows'])
    
    # Prepare data for training
    prepared_data = preprocessor.prepare_for_training(
        data,
        sequence_length=config['model']['sequence_length'],
        test_size=config['training']['test_size'],
        validation_size=config['training']['validation_size']
    )
    
    logging.info("Data preparation completed")
    
    return prepared_data, preprocessor


def train_lstm_model(prepared_data: dict, config: dict) -> tuple:
    """Train LSTM model"""
    logging.info("Training LSTM model...")
    
    # Initialize model
    if config['model']['type'] == 'bidirectional':
        model = BidirectionalLSTMStockPredictor(
            sequence_length=config['model']['sequence_length'],
            n_features=prepared_data['X_train'].shape[2],
            model_params=config['model']['params']
        )
    else:
        model = LSTMStockPredictor(
            sequence_length=config['model']['sequence_length'],
            n_features=prepared_data['X_train'].shape[2],
            model_params=config['model']['params']
        )
    
    # Train model
    history = model.train(
        prepared_data['X_train'],
        prepared_data['y_train'],
        prepared_data['X_val'],
        prepared_data['y_val'],
        model_save_path=config['training']['model_save_path']
    )
    
    # Evaluate model
    metrics = model.evaluate(prepared_data['X_test'], prepared_data['y_test'])
    
    logging.info(f"LSTM model training completed. Test RMSE: {metrics['rmse']:.6f}")
    
    return model, metrics, history


def train_ensemble_model(prepared_data: dict, config: dict) -> tuple:
    """Train ensemble model"""
    logging.info("Training ensemble model...")
    
    # Initialize ensemble
    ensemble = EnsemblePredictor()
    
    # Train ensemble
    training_results = ensemble.train(
        prepared_data['X_train'],
        prepared_data['y_train'],
        prepared_data['X_val'],
        prepared_data['y_val']
    )
    
    # Evaluate ensemble
    metrics = ensemble.evaluate(prepared_data['X_test'], prepared_data['y_test'])
    
    # Save ensemble
    ensemble.save_models(config['training']['ensemble_save_path'])
    
    logging.info(f"Ensemble model training completed. Test RMSE: {metrics['ensemble_rmse']:.6f}")
    
    return ensemble, metrics, training_results


def save_results(results: dict, save_path: str):
    """Save training results"""
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)
    
    logging.info(f"Results saved to {save_path}")


def main():
    parser = argparse.ArgumentParser(description='Train stock prediction models')
    parser.add_argument('--config', type=str, default='configs/training_config.yaml',
                       help='Path to configuration file')
    parser.add_argument('--model-type', type=str, choices=['lstm', 'ensemble', 'both'],
                       default='lstm', help='Type of model to train')
    parser.add_argument('--log-level', type=str, choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       default='INFO', help='Logging level')
    
    args = parser.parse_args()
    
    # Setup logging
    os.makedirs('logs', exist_ok=True)
    setup_logging(args.log_level)
    
    # Load configuration
    config = load_config(args.config)
    if not config:
        logging.error("No configuration loaded")
        return
    
    logging.info(f"Starting training with config: {args.config}")
    
    # Prepare data
    try:
        prepared_data, preprocessor = prepare_data(config)
    except Exception as e:
        logging.error(f"Error preparing data: {e}")
        return
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'config': config,
        'data_info': {
            'total_samples': len(prepared_data['processed_data']),
            'train_samples': len(prepared_data['X_train']),
            'val_samples': len(prepared_data['X_val']),
            'test_samples': len(prepared_data['X_test']),
            'sequence_length': config['model']['sequence_length'],
            'n_features': prepared_data['X_train'].shape[2]
        }
    }
    
    # Train models based on type
    if args.model_type in ['lstm', 'both']:
        try:
            lstm_model, lstm_metrics, history = train_lstm_model(prepared_data, config)
            results['lstm'] = lstm_metrics
            results['lstm']['training_history'] = history
            
            # Save preprocessor for LSTM
            import joblib
            joblib.dump(preprocessor, config['training']['preprocessor_save_path'])
            
        except Exception as e:
            logging.error(f"Error training LSTM model: {e}")
            results['lstm'] = {'error': str(e)}
    
    if args.model_type in ['ensemble', 'both']:
        try:
            ensemble_model, ensemble_metrics, training_results = train_ensemble_model(prepared_data, config)
            results['ensemble'] = ensemble_metrics
            results['ensemble']['individual_models'] = training_results
            
        except Exception as e:
            logging.error(f"Error training ensemble model: {e}")
            results['ensemble'] = {'error': str(e)}
    
    # Save results
    results_path = f"results/training_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    save_results(results, results_path)
    
    logging.info("Training completed successfully")
    
    # Print summary
    print("\n" + "="*50)
    print("TRAINING SUMMARY")
    print("="*50)
    print(f"Symbol: {config['data']['symbol']}")
    print(f"Data Period: {config['data']['period']}")
    print(f"Total Samples: {results['data_info']['total_samples']}")
    
    if 'lstm' in results and 'error' not in results['lstm']:
        print(f"\nLSTM Model Results:")
        print(f"  Test RMSE: {results['lstm']['rmse']:.6f}")
        print(f"  Test MAE: {results['lstm']['mae']:.6f}")
        print(f"  Test R²: {results['lstm']['r2']:.6f}")
    
    if 'ensemble' in results and 'error' not in results['ensemble']:
        print(f"\nEnsemble Model Results:")
        print(f"  Test RMSE: {results['ensemble']['ensemble_rmse']:.6f}")
        print(f"  Test MAE: {results['ensemble']['ensemble_mae']:.6f}")
        print(f"  Test R²: {results['ensemble']['ensemble_r2']:.6f}")
    
    print(f"\nResults saved to: {results_path}")
    print("="*50)


if __name__ == "__main__":
    main()
