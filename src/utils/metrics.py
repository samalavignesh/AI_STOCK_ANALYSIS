"""
Metrics calculation utilities
"""

import numpy as np
import pandas as pd
from typing import Dict, Any
import logging


def calculate_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """
    Calculate comprehensive evaluation metrics
    
    Args:
        y_true: True values
        y_pred: Predicted values
        
    Returns:
        Dictionary of metrics
    """
    # Ensure arrays are 1D
    y_true = y_true.flatten()
    y_pred = y_pred.flatten()
    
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
    
    # Mean Absolute Scaled Error (MASE)
    naive_forecast = np.roll(y_true, 1)[1:]  # Naive forecast (previous value)
    mase = np.mean(np.abs(y_true[1:] - y_pred[1:])) / np.mean(np.abs(y_true[1:] - naive_forecast))
    
    # Symmetric Mean Absolute Percentage Error (sMAPE)
    smape = np.mean(2 * np.abs(y_pred - y_true) / (np.abs(y_pred) + np.abs(y_true))) * 100
    
    return {
        'mse': float(mse),
        'mae': float(mae),
        'rmse': float(rmse),
        'mape': float(mape),
        'r2': float(r2),
        'directional_accuracy': float(directional_accuracy),
        'max_error': float(max_error),
        'theil_u': float(theil_u),
        'mase': float(mase),
        'smape': float(smape)
    }


def print_metrics(metrics: Dict[str, float], title: str = "Model Performance Metrics"):
    """
    Print metrics in a formatted way
    
    Args:
        metrics: Dictionary of metrics
        title: Title for the metrics display
    """
    print(f"\n{title}")
    print("=" * 50)
    
    # Format metrics for display
    metric_names = {
        'mse': 'Mean Squared Error (MSE)',
        'mae': 'Mean Absolute Error (MAE)',
        'rmse': 'Root Mean Squared Error (RMSE)',
        'mape': 'Mean Absolute Percentage Error (MAPE)',
        'r2': 'R-squared (R²)',
        'directional_accuracy': 'Directional Accuracy',
        'max_error': 'Maximum Error',
        'theil_u': "Theil's U Statistic",
        'mase': 'Mean Absolute Scaled Error (MASE)',
        'smape': 'Symmetric MAPE (sMAPE)'
    }
    
    for key, value in metrics.items():
        if key in metric_names:
            name = metric_names[key]
            if key in ['mape', 'directional_accuracy', 'smape']:
                print(f"{name:<35}: {value:.2f}%")
            elif key in ['r2']:
                print(f"{name:<35}: {value:.4f}")
            else:
                print(f"{name:<35}: {value:.6f}")
    
    print("=" * 50)


def calculate_financial_metrics(y_true: np.ndarray, y_pred: np.ndarray, 
                              initial_capital: float = 10000) -> Dict[str, float]:
    """
    Calculate financial performance metrics
    
    Args:
        y_true: True prices
        y_pred: Predicted prices
        initial_capital: Initial capital for trading simulation
        
    Returns:
        Dictionary of financial metrics
    """
    # Simple trading strategy based on predictions
    # Buy when predicted price > current price, sell when predicted price < current price
    
    returns = []
    capital = initial_capital
    position = 0  # 0: no position, 1: long position
    
    for i in range(len(y_pred) - 1):
        current_price = y_true[i]
        next_price = y_true[i + 1]
        predicted_next = y_pred[i + 1]
        
        # Trading decision
        if position == 0 and predicted_next > current_price:
            # Buy
            position = 1
            shares = capital / current_price
        elif position == 1 and predicted_next < current_price:
            # Sell
            position = 0
            capital = shares * current_price
            returns.append((capital - initial_capital) / initial_capital)
    
    # Calculate metrics
    if returns:
        total_return = (capital - initial_capital) / initial_capital
        sharpe_ratio = np.mean(returns) / np.std(returns) if np.std(returns) > 0 else 0
        max_drawdown = calculate_max_drawdown(returns)
    else:
        total_return = 0
        sharpe_ratio = 0
        max_drawdown = 0
    
    # Buy and hold strategy for comparison
    buy_hold_return = (y_true[-1] - y_true[0]) / y_true[0]
    
    return {
        'total_return': float(total_return),
        'buy_hold_return': float(buy_hold_return),
        'sharpe_ratio': float(sharpe_ratio),
        'max_drawdown': float(max_drawdown),
        'final_capital': float(capital),
        'alpha': float(total_return - buy_hold_return)
    }


def calculate_max_drawdown(returns: np.ndarray) -> float:
    """
    Calculate maximum drawdown
    
    Args:
        returns: Array of returns
        
    Returns:
        Maximum drawdown
    """
    cumulative = np.cumprod(1 + np.array(returns))
    running_max = np.maximum.accumulate(cumulative)
    drawdown = (cumulative - running_max) / running_max
    return float(np.min(drawdown))


def calculate_volatility(y_true: np.ndarray, window: int = 30) -> float:
    """
    Calculate price volatility
    
    Args:
        y_true: True prices
        window: Window size for volatility calculation
        
    Returns:
        Volatility
    """
    returns = np.diff(y_true) / y_true[:-1]
    if len(returns) >= window:
        volatility = np.std(returns[-window:]) * np.sqrt(252)  # Annualized
    else:
        volatility = np.std(returns) * np.sqrt(252)
    
    return float(volatility)


def create_performance_report(y_true: np.ndarray, y_pred: np.ndarray,
                           symbol: str = "STOCK") -> Dict[str, Any]:
    """
    Create comprehensive performance report
    
    Args:
        y_true: True values
        y_pred: Predicted values
        symbol: Stock symbol
        
    Returns:
        Performance report dictionary
    """
    # Calculate basic metrics
    basic_metrics = calculate_metrics(y_true, y_pred)
    
    # Calculate financial metrics
    financial_metrics = calculate_financial_metrics(y_true, y_pred)
    
    # Calculate volatility
    volatility = calculate_volatility(y_true)
    
    # Performance assessment
    r2 = basic_metrics['r2']
    mape = basic_metrics['mape']
    
    if r2 > 0.9 and mape < 5:
        performance_level = "Excellent"
    elif r2 > 0.7 and mape < 10:
        performance_level = "Good"
    elif r2 > 0.5 and mape < 20:
        performance_level = "Moderate"
    else:
        performance_level = "Poor"
    
    report = {
        'symbol': symbol,
        'performance_level': performance_level,
        'basic_metrics': basic_metrics,
        'financial_metrics': financial_metrics,
        'volatility': volatility,
        'interpretation': {
            'r2_interpretation': f"Model explains {r2*100:.1f}% of price variance",
            'mape_interpretation': f"Average prediction error: {mape:.2f}%",
            'directional_interpretation': f"Correct direction prediction: {basic_metrics['directional_accuracy']:.1f}%",
            'volatility_interpretation': f"Annualized volatility: {volatility:.2f}%",
            'alpha_interpretation': f"Alpha vs buy-hold: {financial_metrics['alpha']*100:.2f}%"
        }
    }
    
    return report


if __name__ == "__main__":
    # Example usage
    np.random.seed(42)
    
    # Create sample data
    y_true = np.random.randn(100) + 100
    y_pred = y_true + np.random.randn(100) * 5
    
    # Calculate metrics
    metrics = calculate_metrics(y_true, y_pred)
    print_metrics(metrics, "Sample Model Performance")
    
    # Create performance report
    report = create_performance_report(y_true, y_pred, "SAMPLE")
    print(f"\nPerformance Level: {report['performance_level']}")
    
    # Financial metrics
    financial_metrics = calculate_financial_metrics(y_true, y_pred)
    print(f"\nFinancial Performance:")
    print(f"Total Return: {financial_metrics['total_return']*100:.2f}%")
    print(f"Buy & Hold Return: {financial_metrics['buy_hold_return']*100:.2f}%")
    print(f"Sharpe Ratio: {financial_metrics['sharpe_ratio']:.4f}")
