"""
Ensemble Models for Stock Prediction
Combines multiple models for better prediction accuracy
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple, Optional
import logging
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.svm import SVR
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
import os
from datetime import datetime


class EnsemblePredictor:
    """Ensemble of multiple machine learning models for stock prediction"""
    
    def __init__(self, models: Optional[List] = None, weights: Optional[List[float]] = None):
        """
        Initialize ensemble predictor
        
        Args:
            models: List of models to include in ensemble
            weights: Weights for each model (if None, equal weights)
        """
        self.logger = logging.getLogger(__name__)
        
        if models is None:
            # Default models
            self.models = {
                'random_forest': RandomForestRegressor(n_estimators=100, random_state=42),
                'gradient_boost': GradientBoostingRegressor(n_estimators=100, random_state=42),
                'linear_regression': LinearRegression(),
                'ridge': Ridge(alpha=1.0),
                'lasso': Lasso(alpha=0.1),
                'svr': SVR(kernel='rbf', C=1.0, gamma='scale')
            }
        else:
            self.models = models
        
        self.trained_models = {}
        self.weights = weights or [1.0 / len(self.models)] * len(self.models)
        self.feature_names = []
        self.is_trained = False
    
    def prepare_data_for_ml(self, X: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare 3D LSTM data for 2D ML models
        
        Args:
            X: 3D array (samples, timesteps, features)
            y: Target values
            
        Returns:
            Tuple of (X_2d, y) where X_2d is flattened
        """
        # Flatten the sequence dimension
        X_2d = X.reshape(X.shape[0], -1)
        
        return X_2d, y
    
    def train(self, X_train: np.ndarray, y_train: np.ndarray,
              X_val: np.ndarray, y_val: np.ndarray) -> Dict:
        """
        Train all models in the ensemble
        
        Args:
            X_train: Training sequences
            y_train: Training targets
            X_val: Validation sequences
            y_val: Validation targets
            
        Returns:
            Training results
        """
        self.logger.info("Training ensemble models...")
        
        # Prepare data for ML models
        X_train_2d, y_train_2d = self.prepare_data_for_ml(X_train, y_train)
        X_val_2d, y_val_2d = self.prepare_data_for_ml(X_val, y_val)
        
        training_results = {}
        
        for name, model in self.models.items():
            self.logger.info(f"Training {name}...")
            
            try:
                # Train model
                model.fit(X_train_2d, y_train_2d)
                
                # Store trained model
                self.trained_models[name] = model
                
                # Evaluate on validation set
                val_predictions = model.predict(X_val_2d)
                val_mse = mean_squared_error(y_val_2d, val_predictions)
                val_mae = mean_absolute_error(y_val_2d, val_predictions)
                val_r2 = r2_score(y_val_2d, val_predictions)
                
                training_results[name] = {
                    'val_mse': val_mse,
                    'val_mae': val_mae,
                    'val_r2': val_r2,
                    'val_rmse': np.sqrt(val_mse)
                }
                
                self.logger.info(f"{name} - Val MSE: {val_mse:.6f}, Val R²: {val_r2:.6f}")
                
            except Exception as e:
                self.logger.error(f"Error training {name}: {str(e)}")
                continue
        
        self.is_trained = True
        
        # Calculate optimal weights based on validation performance
        self._calculate_optimal_weights(training_results)
        
        return training_results
    
    def _calculate_optimal_weights(self, training_results: Dict):
        """
        Calculate optimal weights based on validation performance
        
        Args:
            training_results: Dictionary of validation results for each model
        """
        if not training_results:
            return
        
        # Use inverse of MSE as weights (better models get higher weights)
        mse_values = [result['val_mse'] for result in training_results.values()]
        inv_mse = [1.0 / mse for mse in mse_values]
        
        # Normalize weights
        total_inv_mse = sum(inv_mse)
        self.weights = [weight / total_inv_mse for weight in inv_mse]
        
        self.logger.info(f"Calculated weights: {dict(zip(training_results.keys(), self.weights))}")
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make ensemble predictions
        
        Args:
            X: Input sequences
            
        Returns:
            Ensemble predictions
        """
        if not self.is_trained:
            raise ValueError("Models not trained. Call train() first.")
        
        # Prepare data for ML models
        X_2d, _ = self.prepare_data_for_ml(X, np.zeros(X.shape[0]))
        
        predictions = []
        
        for name, model in self.trained_models.items():
            try:
                pred = model.predict(X_2d)
                predictions.append(pred)
            except Exception as e:
                self.logger.error(f"Error predicting with {name}: {str(e)}")
                continue
        
        if not predictions:
            raise ValueError("No models available for prediction")
        
        # Weighted average of predictions
        ensemble_pred = np.average(predictions, axis=0, weights=self.weights[:len(predictions)])
        
        return ensemble_pred
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """
        Evaluate ensemble on test data
        
        Args:
            X_test: Test sequences
            y_test: Test targets
            
        Returns:
            Evaluation metrics
        """
        if not self.is_trained:
            raise ValueError("Models not trained. Call train() first.")
        
        # Make predictions
        predictions = self.predict(X_test)
        
        # Calculate metrics
        mse = mean_squared_error(y_test, predictions)
        mae = mean_absolute_error(y_test, predictions)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, predictions)
        
        # Calculate MAPE
        mape = np.mean(np.abs((y_test - predictions) / y_test)) * 100
        
        metrics = {
            'ensemble_mse': mse,
            'ensemble_mae': mae,
            'ensemble_rmse': rmse,
            'ensemble_r2': r2,
            'ensemble_mape': mape
        }
        
        # Evaluate individual models
        X_test_2d, y_test_2d = self.prepare_data_for_ml(X_test, y_test)
        
        for name, model in self.trained_models.items():
            try:
                pred = model.predict(X_test_2d)
                model_mse = mean_squared_error(y_test_2d, pred)
                model_mae = mean_absolute_error(y_test_2d, pred)
                model_r2 = r2_score(y_test_2d, pred)
                
                metrics[f'{name}_mse'] = model_mse
                metrics[f'{name}_mae'] = model_mae
                metrics[f'{name}_r2'] = model_r2
                metrics[f'{name}_rmse'] = np.sqrt(model_mse)
                
            except Exception as e:
                self.logger.error(f"Error evaluating {name}: {str(e)}")
        
        self.logger.info(f"Ensemble evaluation - MSE: {mse:.6f}, R²: {r2:.6f}")
        
        return metrics
    
    def save_models(self, save_dir: str):
        """
        Save all trained models
        
        Args:
            save_dir: Directory to save models
        """
        if not self.is_trained:
            raise ValueError("Models not trained. Call train() first.")
        
        os.makedirs(save_dir, exist_ok=True)
        
        for name, model in self.trained_models.items():
            model_path = os.path.join(save_dir, f"{name}.joblib")
            joblib.dump(model, model_path)
            self.logger.info(f"Saved {name} to {model_path}")
        
        # Save ensemble metadata
        metadata_path = os.path.join(save_dir, "ensemble_metadata.joblib")
        metadata = {
            'weights': self.weights,
            'feature_names': self.feature_names,
            'is_trained': self.is_trained
        }
        joblib.dump(metadata, metadata_path)
        self.logger.info(f"Saved ensemble metadata to {metadata_path}")
    
    def load_models(self, save_dir: str):
        """
        Load trained models
        
        Args:
            save_dir: Directory containing saved models
        """
        # Load ensemble metadata
        metadata_path = os.path.join(save_dir, "ensemble_metadata.joblib")
        if os.path.exists(metadata_path):
            metadata = joblib.load(metadata_path)
            self.weights = metadata['weights']
            self.feature_names = metadata['feature_names']
            self.is_trained = metadata['is_trained']
        
        # Load individual models
        for name in self.models.keys():
            model_path = os.path.join(save_dir, f"{name}.joblib")
            if os.path.exists(model_path):
                self.trained_models[name] = joblib.load(model_path)
                self.logger.info(f"Loaded {name} from {model_path}")
        
        if not self.trained_models:
            raise ValueError("No models found in save directory")
    
    def get_feature_importance(self, feature_names: List[str]) -> Dict:
        """
        Get feature importance from tree-based models
        
        Args:
            feature_names: List of feature names
            
        Returns:
            Dictionary of feature importances
        """
        if not self.is_trained:
            raise ValueError("Models not trained. Call train() first.")
        
        importance_dict = {}
        
        # Get importance from Random Forest
        if 'random_forest' in self.trained_models:
            rf_importance = self.trained_models['random_forest'].feature_importances_
            importance_dict['random_forest'] = dict(zip(feature_names, rf_importance))
        
        # Get importance from Gradient Boosting
        if 'gradient_boost' in self.trained_models:
            gb_importance = self.trained_models['gradient_boost'].feature_importances_
            importance_dict['gradient_boost'] = dict(zip(feature_names, gb_importance))
        
        # Calculate average importance
        if importance_dict:
            avg_importance = {}
            for feature_name in feature_names:
                avg_importance[feature_name] = np.mean([
                    model_imp.get(feature_name, 0) for model_imp in importance_dict.values()
                ])
            importance_dict['average'] = avg_importance
        
        return importance_dict
    
    def cross_validate(self, X: np.ndarray, y: np.ndarray, cv_folds: int = 5) -> Dict:
        """
        Perform cross-validation on ensemble
        
        Args:
            X: Input sequences
            y: Target values
            cv_folds: Number of cross-validation folds
            
        Returns:
            Cross-validation results
        """
        from sklearn.model_selection import KFold
        
        # Prepare data
        X_2d, y_2d = self.prepare_data_for_ml(X, y)
        
        kf = KFold(n_splits=cv_folds, shuffle=True, random_state=42)
        
        cv_results = {}
        
        for name, model in self.models.items():
            fold_scores = []
            
            for fold, (train_idx, val_idx) in enumerate(kf.split(X_2d)):
                X_fold_train, X_fold_val = X_2d[train_idx], X_2d[val_idx]
                y_fold_train, y_fold_val = y_2d[train_idx], y_2d[val_idx]
                
                try:
                    # Train on fold
                    model.fit(X_fold_train, y_fold_train)
                    
                    # Evaluate on validation
                    pred = model.predict(X_fold_val)
                    mse = mean_squared_error(y_fold_val, pred)
                    fold_scores.append(mse)
                    
                except Exception as e:
                    self.logger.error(f"Error in fold {fold} for {name}: {str(e)}")
                    fold_scores.append(float('inf'))
            
            cv_results[name] = {
                'mean_mse': np.mean(fold_scores),
                'std_mse': np.std(fold_scores),
                'fold_scores': fold_scores
            }
        
        return cv_results


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Create sample data
    np.random.seed(42)
    sequence_length = 30
    n_features = 15
    n_samples = 1000
    
    X = np.random.randn(n_samples, sequence_length, n_features)
    y = np.random.randn(n_samples)
    
    # Split data
    split_idx = int(0.8 * n_samples)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # Further split train into train and validation
    val_idx = int(0.8 * len(X_train))
    X_train_final, X_val = X_train[:val_idx], X_train[val_idx:]
    y_train_final, y_val = y_train[:val_idx], y_train[val_idx:]
    
    # Create and train ensemble
    ensemble = EnsemblePredictor()
    
    # Train models
    training_results = ensemble.train(X_train_final, y_train_final, X_val, y_val)
    
    # Evaluate on test set
    test_metrics = ensemble.evaluate(X_test, y_test)
    
    print("Training results:")
    for name, results in training_results.items():
        print(f"{name}: MSE = {results['val_mse']:.6f}")
    
    print("\nTest results:")
    for metric, value in test_metrics.items():
        print(f"{metric}: {value:.6f}")
    
    # Make predictions
    predictions = ensemble.predict(X_test[:5])
    print(f"\nSample predictions: {predictions}")
