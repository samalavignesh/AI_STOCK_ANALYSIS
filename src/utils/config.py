"""
Configuration management utilities
"""

import yaml
import os
from typing import Dict, Any, Optional
import logging


class ConfigManager:
    """Manages configuration files and settings"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration manager
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.config = {}
        self.logger = logging.getLogger(__name__)
        
        if config_path and os.path.exists(config_path):
            self.load_config(config_path)
    
    def load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Loaded configuration dictionary
        """
        try:
            with open(config_path, 'r') as file:
                self.config = yaml.safe_load(file)
            
            self.logger.info(f"Configuration loaded from {config_path}")
            return self.config
            
        except Exception as e:
            self.logger.error(f"Error loading configuration: {str(e)}")
            return {}
    
    def save_config(self, config_path: str, config: Optional[Dict[str, Any]] = None):
        """
        Save configuration to YAML file
        
        Args:
            config_path: Path to save configuration
            config: Configuration dictionary to save
        """
        config_to_save = config or self.config
        
        try:
            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            
            with open(config_path, 'w') as file:
                yaml.dump(config_to_save, file, default_flow_style=False, indent=2)
            
            self.logger.info(f"Configuration saved to {config_path}")
            
        except Exception as e:
            self.logger.error(f"Error saving configuration: {str(e)}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any):
        """
        Set configuration value using dot notation
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def update(self, updates: Dict[str, Any]):
        """
        Update configuration with new values
        
        Args:
            updates: Dictionary of updates
        """
        for key, value in updates.items():
            self.set(key, value)
    
    def get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration
        
        Returns:
            Default configuration dictionary
        """
        return {
            'data': {
                'cache_dir': 'data/raw',
                'symbol': 'RELIANCE.NS',
                'period': '5y',
                'use_cached': True
            },
            'preprocessing': {
                'scaler': 'minmax'
            },
            'features': {
                'use_technical_indicators': True,
                'use_custom_features': True,
                'use_lag_features': True,
                'use_rolling_features': True,
                'lag_periods': [1, 2, 3, 5, 10],
                'rolling_windows': [5, 10, 20, 30]
            },
            'model': {
                'type': 'lstm',
                'sequence_length': 60,
                'params': {
                    'lstm_units': [128, 64, 32],
                    'dropout_rate': 0.2,
                    'recurrent_dropout': 0.2,
                    'dense_units': 32,
                    'learning_rate': 0.001,
                    'batch_size': 32,
                    'epochs': 100,
                    'patience': 10
                }
            },
            'training': {
                'test_size': 0.2,
                'validation_size': 0.2,
                'model_save_path': 'models/best_lstm_model.h5',
                'ensemble_save_path': 'models/ensemble',
                'preprocessor_save_path': 'models/preprocessor.joblib'
            },
            'prediction': {
                'data_period': '1y',
                'model_path': 'models/best_lstm_model.h5',
                'ensemble_path': 'models/ensemble',
                'preprocessor_path': 'models/preprocessor.joblib'
            },
            'evaluation': {
                'period': '6mo',
                'test_size': 0.2,
                'model_path': 'models/best_lstm_model.h5',
                'ensemble_path': 'models/ensemble',
                'preprocessor_path': 'models/preprocessor.joblib'
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            }
        }
    
    def create_default_config(self, config_path: str):
        """
        Create default configuration file
        
        Args:
            config_path: Path to create configuration file
        """
        default_config = self.get_default_config()
        self.save_config(config_path, default_config)
        self.config = default_config
    
    def validate_config(self) -> bool:
        """
        Validate configuration
        
        Returns:
            True if configuration is valid, False otherwise
        """
        required_sections = ['data', 'model', 'training']
        
        for section in required_sections:
            if section not in self.config:
                self.logger.error(f"Missing required configuration section: {section}")
                return False
        
        # Validate model parameters
        if 'sequence_length' not in self.config['model']:
            self.logger.error("Missing sequence_length in model configuration")
            return False
        
        # Validate data configuration
        if 'symbol' not in self.config['data']:
            self.logger.error("Missing symbol in data configuration")
            return False
        
        self.logger.info("Configuration validation passed")
        return True


if __name__ == "__main__":
    # Example usage
    config_manager = ConfigManager()
    
    # Create default configuration
    config_manager.create_default_config("configs/default_config.yaml")
    
    # Load configuration
    config_manager.load_config("configs/default_config.yaml")
    
    # Get configuration values
    symbol = config_manager.get('data.symbol')
    sequence_length = config_manager.get('model.sequence_length')
    
    print(f"Symbol: {symbol}")
    print(f"Sequence Length: {sequence_length}")
    
    # Update configuration
    config_manager.set('data.symbol', 'TCS.NS')
    config_manager.set('model.sequence_length', 30)
    
    # Save updated configuration
    config_manager.save_config("configs/updated_config.yaml")
