"""
Visualization utilities for stock prediction
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import logging


class StockPlotter:
    """Comprehensive plotting utilities for stock analysis"""
    
    def __init__(self, style: str = 'seaborn-v0_8', figsize: Tuple[int, int] = (12, 8)):
        """
        Initialize stock plotter
        
        Args:
            style: Matplotlib style
            figsize: Default figure size
        """
        self.style = style
        self.figsize = figsize
        self.logger = logging.getLogger(__name__)
        
        # Set style
        plt.style.use(style)
        sns.set_palette("husl")
    
    def plot_stock_price(self, data: pd.DataFrame, symbol: str = "STOCK",
                        save_path: Optional[str] = None, show_volume: bool = True) -> None:
        """
        Plot stock price with optional volume
        
        Args:
            data: DataFrame with OHLCV data
            symbol: Stock symbol
            save_path: Path to save plot
            show_volume: Whether to show volume subplot
        """
        if show_volume:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=self.figsize, 
                                          gridspec_kw={'height_ratios': [3, 1]})
        else:
            fig, ax1 = plt.subplots(figsize=self.figsize)
        
        # Plot price
        ax1.plot(data['Date'], data['Close'], label='Close Price', linewidth=2)
        ax1.set_title(f'{symbol} Stock Price', fontsize=16, fontweight='bold')
        ax1.set_ylabel('Price (₹)', fontsize=12)
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        
        # Format y-axis
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x:,.0f}'))
        
        if show_volume:
            # Plot volume
            ax2.bar(data['Date'], data['Volume'], alpha=0.7, color='skyblue')
            ax2.set_title('Trading Volume', fontsize=12)
            ax2.set_ylabel('Volume', fontsize=10)
            ax2.grid(True, alpha=0.3)
            
            # Format y-axis for volume
            ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/1e6:.1f}M'))
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Stock price plot saved to {save_path}")
        
        plt.show()
    
    def plot_predictions(self, y_true: np.ndarray, y_pred: np.ndarray, 
                        dates: np.ndarray, symbol: str = "STOCK",
                        save_path: Optional[str] = None) -> None:
        """
        Plot predictions vs actual values
        
        Args:
            y_true: True values
            y_pred: Predicted values
            dates: Date array
            symbol: Stock symbol
            save_path: Path to save plot
        """
        plt.figure(figsize=self.figsize)
        
        # Plot actual values
        plt.plot(dates, y_true, label='Actual', color='blue', linewidth=2, alpha=0.7)
        
        # Plot predicted values
        plt.plot(dates, y_pred, label='Predicted', color='red', linewidth=2, alpha=0.7)
        
        plt.title(f'{symbol} Stock Price Prediction', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Price (₹)', fontsize=12)
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        
        # Format y-axis
        plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x:,.0f}'))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Prediction plot saved to {save_path}")
        
        plt.show()
    
    def plot_residuals(self, y_true: np.ndarray, y_pred: np.ndarray,
                      dates: np.ndarray, symbol: str = "STOCK",
                      save_path: Optional[str] = None) -> None:
        """
        Plot residual analysis
        
        Args:
            y_true: True values
            y_pred: Predicted values
            dates: Date array
            symbol: Stock symbol
            save_path: Path to save plot
        """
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
        
        plt.suptitle(f'{symbol} - Residual Analysis', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Residuals plot saved to {save_path}")
        
        plt.show()
    
    def plot_feature_importance(self, feature_importance: Dict[str, float],
                               top_n: int = 20, save_path: Optional[str] = None) -> None:
        """
        Plot feature importance
        
        Args:
            feature_importance: Dictionary of feature importances
            top_n: Number of top features to show
            save_path: Path to save plot
        """
        # Sort features by importance
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:top_n]
        
        features, importance = zip(*sorted_features)
        
        plt.figure(figsize=(12, 8))
        
        # Create horizontal bar plot
        bars = plt.barh(range(len(features)), importance, color='skyblue', alpha=0.7)
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            width = bar.get_width()
            plt.text(width + 0.001, bar.get_y() + bar.get_height()/2,
                    f'{width:.3f}', ha='left', va='center')
        
        plt.yticks(range(len(features)), features)
        plt.xlabel('Importance', fontsize=12)
        plt.title(f'Top {top_n} Feature Importance', fontsize=16, fontweight='bold')
        plt.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Feature importance plot saved to {save_path}")
        
        plt.show()
    
    def plot_training_history(self, history: Dict, save_path: Optional[str] = None) -> None:
        """
        Plot training history
        
        Args:
            history: Training history dictionary
            save_path: Path to save plot
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Plot loss
        epochs = range(1, len(history['loss']) + 1)
        ax1.plot(epochs, history['loss'], label='Training Loss', color='blue')
        if 'val_loss' in history:
            ax1.plot(epochs, history['val_loss'], label='Validation Loss', color='red')
        ax1.set_title('Model Loss', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Loss')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot metrics
        if 'mae' in history:
            ax2.plot(epochs, history['mae'], label='Training MAE', color='green')
            if 'val_mae' in history:
                ax2.plot(epochs, history['val_mae'], label='Validation MAE', color='orange')
            ax2.set_title('Model MAE', fontsize=14, fontweight='bold')
            ax2.set_ylabel('MAE')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        ax2.set_xlabel('Epoch')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Training history plot saved to {save_path}")
        
        plt.show()
    
    def plot_technical_indicators(self, data: pd.DataFrame, symbol: str = "STOCK",
                                indicators: List[str] = None,
                                save_path: Optional[str] = None) -> None:
        """
        Plot technical indicators
        
        Args:
            data: DataFrame with OHLCV and indicators
            symbol: Stock symbol
            indicators: List of indicators to plot
            save_path: Path to save plot
        """
        if indicators is None:
            indicators = ['RSI_14', 'MACD', 'BB_upper', 'BB_lower']
        
        # Filter available indicators
        available_indicators = [ind for ind in indicators if ind in data.columns]
        
        if not available_indicators:
            self.logger.warning("No technical indicators found in data")
            return
        
        n_indicators = len(available_indicators)
        fig, axes = plt.subplots(n_indicators + 1, 1, figsize=(12, 2 * (n_indicators + 1)))
        
        # Plot price
        axes[0].plot(data['Date'], data['Close'], label='Close Price', linewidth=2)
        
        # Plot Bollinger Bands if available
        if 'BB_upper' in available_indicators and 'BB_lower' in available_indicators:
            axes[0].plot(data['Date'], data['BB_upper'], label='BB Upper', alpha=0.7, linestyle='--')
            axes[0].plot(data['Date'], data['BB_lower'], label='BB Lower', alpha=0.7, linestyle='--')
            axes[0].fill_between(data['Date'], data['BB_upper'], data['BB_lower'], alpha=0.1)
        
        axes[0].set_title(f'{symbol} Price and Technical Indicators', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Price (₹)')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Plot indicators
        for i, indicator in enumerate(available_indicators):
            if indicator in ['BB_upper', 'BB_lower']:
                continue  # Already plotted with price
                
            ax = axes[i + 1]
            ax.plot(data['Date'], data[indicator], label=indicator, linewidth=1.5)
            ax.set_title(indicator)
            ax.set_ylabel('Value')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Add reference lines for specific indicators
            if 'RSI' in indicator:
                ax.axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought')
                ax.axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Technical indicators plot saved to {save_path}")
        
        plt.show()
    
    def plot_correlation_matrix(self, data: pd.DataFrame, save_path: Optional[str] = None) -> None:
        """
        Plot correlation matrix
        
        Args:
            data: DataFrame with numerical features
            save_path: Path to save plot
        """
        # Select only numerical columns
        numerical_data = data.select_dtypes(include=[np.number])
        
        # Calculate correlation matrix
        correlation_matrix = numerical_data.corr()
        
        plt.figure(figsize=(12, 10))
        
        # Create heatmap
        sns.heatmap(correlation_matrix, annot=False, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5)
        
        plt.title('Feature Correlation Matrix', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            self.logger.info(f"Correlation matrix plot saved to {save_path}")
        
        plt.show()
    
    def create_interactive_plot(self, data: pd.DataFrame, symbol: str = "STOCK") -> go.Figure:
        """
        Create interactive plot using Plotly
        
        Args:
            data: DataFrame with OHLCV data
            symbol: Stock symbol
            
        Returns:
            Plotly figure
        """
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=(f'{symbol} Stock Price', 'Volume'),
            row_heights=[0.7, 0.3]
        )
        
        # Add candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data['Date'],
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Add volume bars
        fig.add_trace(
            go.Bar(
                x=data['Date'],
                y=data['Volume'],
                name='Volume',
                marker_color='lightblue'
            ),
            row=2, col=1
        )
        
        # Update layout
        fig.update_layout(
            title=f'{symbol} Interactive Stock Chart',
            yaxis_title='Price (₹)',
            xaxis_rangeslider_visible=False,
            height=600
        )
        
        return fig


if __name__ == "__main__":
    # Example usage
    import pandas as pd
    import numpy as np
    
    # Create sample data
    dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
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
    
    plotter = StockPlotter()
    
    # Plot stock price
    plotter.plot_stock_price(sample_data, "SAMPLE", show_volume=True)
    
    # Create sample predictions
    y_true = sample_data['Close'].values
    y_pred = y_true + np.random.randn(len(y_true)) * 5
    
    plotter.plot_predictions(y_true, y_pred, dates, "SAMPLE")
    plotter.plot_residuals(y_true, y_pred, dates, "SAMPLE")
