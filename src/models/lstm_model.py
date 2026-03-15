"""
LSTM Model for Stock Price Prediction
Deep learning model using TensorFlow/Keras for time series forecasting
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.metrics import MeanAbsoluteError, MeanSquaredError
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Optional, List
import logging
import os
from datetime import datetime


class LSTMStockPredictor:
    """LSTM-based stock price prediction model"""
    
    def __init__(self, sequence_length: int = 60, n_features: int = 1,
                 model_params: Optional[Dict] = None):
        """
        Initialize the LSTM model
        
        Args:
            sequence_length: Length of input sequences
            n_features: Number of features per timestep
            model_params: Dictionary of model hyperparameters
        """
        self.sequence_length = sequence_length
        self.n_features = n_features
        self.model = None
        self.history = None
        self.logger = logging.getLogger(__name__)
        
        # Default model parameters
        default_params = {
            'lstm_units': [128, 64, 32],
            'dropout_rate': 0.2,
            'recurrent_dropout': 0.2,
            'dense_units': 32,
            'learning_rate': 0.001,
            'batch_size': 32,
            'epochs': 100,
            'patience': 10
        }
        
        self.params = {**default_params, **(model_params or {})}
    
    def build_model(self) -> keras.Model:
        """
        Build the LSTM model architecture
        
        Returns:
            Compiled Keras model
        """
        self.logger.info("Building LSTM model...")
        
        # Input layer
        input_layer = layers.Input(shape=(self.sequence_length, self.n_features))
        
        # LSTM layers
        x = input_layer
        for i, units in enumerate(self.params['lstm_units']):
            return_sequences = i < len(self.params['lstm_units']) - 1
            
            x = layers.LSTM(
                units=units,
                return_sequences=return_sequences,
                dropout=self.params['dropout_rate'],
                recurrent_dropout=self.params['recurrent_dropout'],
                name=f'lstm_{i+1}'
            )(x)
            
            # Add batch normalization after each LSTM layer
            x = layers.BatchNormalization(name=f'batch_norm_{i+1}')(x)
        
        # Dense layers
        x = layers.Dense(self.params['dense_units'], activation='relu', name='dense_1')(x)
        x = layers.Dropout(self.params['dropout_rate'], name='dropout_dense')(x)
        
        # Output layer
        output_layer = layers.Dense(1, activation='linear', name='output')(x)
        
        # Create model
        model = models.Model(inputs=input_layer, outputs=output_layer, name='LSTM_Stock_Predictor')
        
        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=self.params['learning_rate']),
            loss='mse',
            metrics=[
                MeanAbsoluteError(name='mae'),
                MeanSquaredError(name='mse'),
                RootMeanSquaredError(name='rmse')
            ]
        )
        
        self.model = model
        self.logger.info(f"Model built with {model.count_params():,} parameters")
        
        return model
    
    def create_callbacks(self, model_save_path: str) -> List[callbacks.Callback]:
        """
        Create training callbacks
        
        Args:
            model_save_path: Path to save the best model
            
        Returns:
            List of callbacks
        """
        callback_list = []
        
        # Model checkpoint
        checkpoint = callbacks.ModelCheckpoint(
            filepath=model_save_path,
            monitor='val_loss',
            save_best_only=True,
            save_weights_only=False,
            mode='min',
            verbose=1
        )
        callback_list.append(checkpoint)
        
        # Early stopping
        early_stopping = callbacks.EarlyStopping(
            monitor='val_loss',
            patience=self.params['patience'],
            restore_best_weights=True,
            mode='min',
            verbose=1
        )
        callback_list.append(early_stopping)
        
        # Reduce learning rate on plateau
        reduce_lr = callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            mode='min',
            verbose=1
        )
        callback_list.append(reduce_lr)
        
        # TensorBoard callback
        log_dir = os.path.join("logs", f"fit_{datetime.now().strftime('%Y%m%d-%H%M%S')}")
        tensorboard = callbacks.TensorBoard(log_dir=log_dir, histogram_freq=1)
        callback_list.append(tensorboard)
        
        return callback_list
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray,
              X_val: np.ndarray, y_val: np.ndarray,
              model_save_path: str = "models/best_model.h5") -> Dict:
        """
        Train the LSTM model
        
        Args:
            X_train: Training sequences
            y_train: Training targets
            X_val: Validation sequences
            y_val: Validation targets
            model_save_path: Path to save the best model
            
        Returns:
            Training history
        """
        if self.model is None:
            self.build_model()
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
        
        # Create callbacks
        callback_list = self.create_callbacks(model_save_path)
        
        self.logger.info("Starting model training...")
        
        # Train model
        self.history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=self.params['epochs'],
            batch_size=self.params['batch_size'],
            callbacks=callback_list,
            verbose=1
        )
        
        self.logger.info("Model training completed")
        
        return self.history.history
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions using the trained model
        
        Args:
            X: Input sequences
            
        Returns:
            Predictions
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        predictions = self.model.predict(X)
        return predictions.flatten()
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Evaluate the model on test data
        
        Args:
            X_test: Test sequences
            y_test: Test targets
            
        Returns:
            Evaluation metrics
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Make predictions
        predictions = self.predict(X_test)
        
        # Calculate metrics
        mse = np.mean((predictions - y_test) ** 2)
        mae = np.mean(np.abs(predictions - y_test))
        rmse = np.sqrt(mse)
        
        # Calculate MAPE (Mean Absolute Percentage Error)
        mape = np.mean(np.abs((y_test - predictions) / y_test)) * 100
        
        # Calculate R-squared
        ss_res = np.sum((y_test - predictions) ** 2)
        ss_tot = np.sum((y_test - np.mean(y_test)) ** 2)
        r2 = 1 - (ss_res / ss_tot)
        
        metrics = {
            'mse': mse,
            'mae': mae,
            'rmse': rmse,
            'mape': mape,
            'r2': r2
        }
        
        self.logger.info(f"Evaluation metrics: {metrics}")
        
        return metrics
    
    def save_model(self, filepath: str):
        """
        Save the trained model
        
        Args:
            filepath: Path to save the model
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        self.model.save(filepath)
        self.logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """
        Load a trained model
        
        Args:
            filepath: Path to the saved model
        """
        self.model = keras.models.load_model(filepath, custom_objects={'RootMeanSquaredError': RootMeanSquaredError})
        self.logger.info(f"Model loaded from {filepath}")
    
    def plot_training_history(self, save_path: Optional[str] = None):
        """
        Plot training history
        
        Args:
            save_path: Path to save the plot
        """
        if self.history is None:
            raise ValueError("No training history available")
        
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Plot loss
        ax1.plot(self.history.history['loss'], label='Training Loss')
        ax1.plot(self.history.history['val_loss'], label='Validation Loss')
        ax1.set_title('Model Loss')
        ax1.set_ylabel('Loss')
        ax1.legend()
        ax1.grid(True)
        
        # Plot MAE
        ax2.plot(self.history.history['mae'], label='Training MAE')
        ax2.plot(self.history.history['val_mae'], label='Validation MAE')
        ax2.set_title('Model MAE')
        ax2.set_ylabel('MAE')
        ax2.set_xlabel('Epoch')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Training history plot saved to {save_path}")
        
        plt.show()
    
    def predict_next_days(self, last_sequence: np.ndarray, n_days: int = 5) -> np.ndarray:
        """
        Predict stock prices for the next n days
        
        Args:
            last_sequence: Last available sequence of data
            n_days: Number of days to predict
            
        Returns:
            Array of predictions for the next n days
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        predictions = []
        current_sequence = last_sequence.copy()
        
        for _ in range(n_days):
            # Make prediction for next day
            pred = self.model.predict(current_sequence[np.newaxis, :, :], verbose=0)
            predictions.append(pred[0, 0])
            
            # Update sequence by removing first element and adding prediction
            current_sequence = np.roll(current_sequence, -1, axis=0)
            # Set the last element's first feature to the prediction
            current_sequence[-1, 0] = pred[0, 0]
        
        return np.array(predictions)


class RootMeanSquaredError(keras.metrics.Metric):
    """Custom RMSE metric"""
    
    def __init__(self, name='rmse', **kwargs):
        super(RootMeanSquaredError, self).__init__(name=name, **kwargs)
        self.sum_of_squares = self.add_weight(name='sum_of_squares', initializer='zeros')
        self.total_samples = self.add_weight(name='total_samples', initializer='zeros')
    
    def update_state(self, y_true, y_pred, sample_weight=None):
        y_pred = tf.cast(y_pred, tf.float32)
        y_true = tf.cast(y_true, tf.float32)
        
        if sample_weight is not None:
            sample_weight = tf.cast(sample_weight, tf.float32)
            sum_of_squares = tf.reduce_sum(sample_weight * tf.square(y_true - y_pred))
            total_samples = tf.reduce_sum(sample_weight)
        else:
            sum_of_squares = tf.reduce_sum(tf.square(y_true - y_pred))
            total_samples = tf.cast(tf.size(y_true), tf.float32)
        
        self.sum_of_squares.assign_add(sum_of_squares)
        self.total_samples.assign_add(total_samples)
    
    def result(self):
        return tf.sqrt(self.sum_of_squares / self.total_samples)
    
    def reset_states(self):
        self.sum_of_squares.assign(0.0)
        self.total_samples.assign(0.0)


class BidirectionalLSTMStockPredictor(LSTMStockPredictor):
    """Bidirectional LSTM model for stock prediction"""
    
    def build_model(self) -> keras.Model:
        """
        Build the Bidirectional LSTM model architecture
        
        Returns:
            Compiled Keras model
        """
        self.logger.info("Building Bidirectional LSTM model...")
        
        # Input layer
        input_layer = layers.Input(shape=(self.sequence_length, self.n_features))
        
        # Bidirectional LSTM layers
        x = input_layer
        for i, units in enumerate(self.params['lstm_units']):
            return_sequences = i < len(self.params['lstm_units']) - 1
            
            x = layers.Bidirectional(
                layers.LSTM(
                    units=units,
                    return_sequences=return_sequences,
                    dropout=self.params['dropout_rate'],
                    recurrent_dropout=self.params['recurrent_dropout']
                ),
                name=f'bidirectional_lstm_{i+1}'
            )(x)
            
            # Add batch normalization after each LSTM layer
            x = layers.BatchNormalization(name=f'batch_norm_{i+1}')(x)
        
        # Dense layers
        x = layers.Dense(self.params['dense_units'], activation='relu', name='dense_1')(x)
        x = layers.Dropout(self.params['dropout_rate'], name='dropout_dense')(x)
        
        # Output layer
        output_layer = layers.Dense(1, activation='linear', name='output')(x)
        
        # Create model
        model = models.Model(inputs=input_layer, outputs=output_layer, name='Bidirectional_LSTM_Stock_Predictor')
        
        # Compile model
        model.compile(
            optimizer=Adam(learning_rate=self.params['learning_rate']),
            loss='mse',
            metrics=[
                MeanAbsoluteError(name='mae'),
                MeanSquaredError(name='mse'),
                RootMeanSquaredError(name='rmse')
            ]
        )
        
        self.model = model
        self.logger.info(f"Bidirectional model built with {model.count_params():,} parameters")
        
        return model


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Create sample data
    np.random.seed(42)
    sequence_length = 60
    n_features = 10
    n_samples = 1000
    
    X_train = np.random.randn(800, sequence_length, n_features)
    y_train = np.random.randn(800)
    X_val = np.random.randn(100, sequence_length, n_features)
    y_val = np.random.randn(100)
    X_test = np.random.randn(100, sequence_length, n_features)
    y_test = np.random.randn(100)
    
    # Create and train model
    model_params = {
        'lstm_units': [64, 32],
        'dropout_rate': 0.2,
        'learning_rate': 0.001,
        'epochs': 10,
        'batch_size': 32
    }
    
    predictor = LSTMStockPredictor(
        sequence_length=sequence_length,
        n_features=n_features,
        model_params=model_params
    )
    
    # Train the model
    history = predictor.train(X_train, y_train, X_val, y_val)
    
    # Evaluate the model
    metrics = predictor.evaluate(X_test, y_test)
    print(f"Evaluation metrics: {metrics}")
    
    # Make predictions
    predictions = predictor.predict(X_test[:5])
    print(f"Sample predictions: {predictions}")
