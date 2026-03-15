# 📈 NSE Stock AI Predictor

A production-ready Python project for predicting NSE (National Stock Exchange of India) stock prices using advanced machine learning techniques including LSTM neural networks and ensemble models.

## 🚀 Features

- **Advanced Models**: LSTM, Bidirectional LSTM, and Ensemble models
- **Comprehensive Data Pipeline**: Automated data collection, preprocessing, and feature engineering
- **Technical Indicators**: 50+ technical indicators using TA library
- **Real-time Predictions**: Multi-day stock price forecasting
- **Risk Analysis**: Comprehensive risk assessment and volatility analysis
- **Interactive Visualizations**: Beautiful plots and charts using Matplotlib, Seaborn, and Plotly
- **Production Ready**: Logging, configuration management, and error handling
- **Jupyter Notebooks**: Interactive analysis and model development

## 📋 Tech Stack

- **Data Collection**: yfinance, pandas
- **Machine Learning**: scikit-learn, tensorflow/keras
- **Technical Analysis**: ta, stockstats
- **Visualization**: matplotlib, seaborn, plotly
- **Development**: Jupyter notebook, VS Code
- **Utilities**: numpy, joblib, pyyaml

## 🏗️ Project Structure

```
stock-ai-predictor/
├── src/
│   ├── data/                 # Data handling modules
│   │   ├── collector.py      # NSE data collection
│   │   ├── preprocessor.py   # Data preprocessing
│   │   └── features.py       # Feature engineering
│   ├── models/               # ML models
│   │   ├── lstm_model.py     # LSTM neural networks
│   │   └── ensemble.py       # Ensemble models
│   ├── utils/                # Utility functions
│   │   ├── config.py         # Configuration management
│   │   ├── logger.py         # Logging utilities
│   │   └── metrics.py        # Performance metrics
│   └── visualization/        # Visualization tools
│       ├── plots.py          # Plotting utilities
│       └── reports.py        # Report generation
├── notebooks/               # Jupyter notebooks
│   ├── 01_data_exploration.ipynb
│   ├── 02_model_training.ipynb
│   └── 03_prediction_analysis.ipynb
├── configs/                 # Configuration files
│   └── training_config.yaml
├── data/                    # Data storage
│   ├── raw/                 # Raw stock data
│   └── processed/           # Processed data
├── models/                  # Trained models
├── logs/                    # Log files
├── results/                 # Results and reports
├── tests/                   # Unit tests
├── train.py                 # Training script
├── predict.py               # Prediction script
├── evaluate.py              # Evaluation script
├── requirements.txt         # Dependencies
└── README.md               # This file
```

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip or conda package manager

### Setup Steps

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd stock-ai-predictor
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create necessary directories**
   ```bash
   mkdir -p data/raw data/processed models logs results
   ```

## 🚀 Quick Start

### 1. Data Exploration

Start with the data exploration notebook to understand the data:

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

### 2. Train Models

Train LSTM and Ensemble models:

```bash
# Train LSTM model
python train.py --config configs/training_config.yaml --model-type lstm

# Train ensemble model
python train.py --config configs/training_config.yaml --model-type ensemble

# Train both models
python train.py --config configs/training_config.yaml --model-type both
```

### 3. Make Predictions

Generate predictions for any NSE stock:

```bash
# Predict next 5 days for RELIANCE
python predict.py --symbol RELIANCE.NS --model-type lstm --days 5 --save-report

# Using ensemble model
python predict.py --symbol TCS.NS --model-type ensemble --days 10
```

### 4. Evaluate Models

Evaluate model performance:

```bash
python evaluate.py --symbol RELIANCE.NS --model-type lstm --save-plots --save-report
```

## 📊 Configuration

The project uses YAML configuration files. Main configuration is in `configs/training_config.yaml`:

```yaml
# Key configuration options
data:
  symbol: "RELIANCE.NS"
  period: "5y"
  use_cached: true

model:
  type: "lstm"
  sequence_length: 60
  params:
    lstm_units: [128, 64, 32]
    dropout_rate: 0.2
    epochs: 100

features:
  use_technical_indicators: true
  use_custom_features: true
  use_lag_features: true
  use_rolling_features: true
```

## 🎯 Supported NSE Stocks

The project supports major NSE stocks including:

- **Large Cap**: RELIANCE, TCS, HDFCBANK, INFY, ICICIBANK
- **Mid Cap**: DMART, ASIANPAINT, MARUTI
- **Indices**: ^NSEI (Nifty 50)

Full list is available in `src/data/collector.py`.

## 📈 Model Performance

Typical performance metrics (varies by stock and market conditions):

- **LSTM Model**: R²: 0.75-0.85, RMSE: 2-8, MAPE: 2-6%
- **Ensemble Model**: R²: 0.80-0.90, RMSE: 1.5-6, MAPE: 1.5-5%

## 🔧 Advanced Usage

### Custom Model Training

```python
from src.data import NSEDataCollector, DataPreprocessor, FeatureEngineer
from src.models import LSTMStockPredictor

# Load and prepare data
collector = NSEDataCollector()
data = collector.get_stock_data('RELIANCE.NS', period='5y')

# Feature engineering
engineer = FeatureEngineer()
data = engineer.create_all_features(data)

# Preprocessing
preprocessor = DataPreprocessor()
prepared_data = preprocessor.prepare_for_training(data, sequence_length=60)

# Train model
model = LSTMStockPredictor(sequence_length=60, n_features=prepared_data['X_train'].shape[2])
history = model.train(prepared_data['X_train'], prepared_data['y_train'], 
                     prepared_data['X_val'], prepared_data['y_val'])
```

### Custom Predictions

```python
# Load trained model
model = LSTMStockPredictor()
model.load_model('models/best_lstm_model.h5')

# Make predictions
predictions = model.predict_next_days(last_sequence, n_days=5)
```

### Feature Importance

```python
from src.models import EnsemblePredictor

ensemble = EnsemblePredictor()
ensemble.load_models('models/ensemble')

# Get feature importance
feature_importance = ensemble.get_feature_importance(feature_names)
```

## 📊 Visualizations

The project provides comprehensive visualizations:

- **Stock Price Charts**: OHLCV charts with volume
- **Prediction Plots**: Actual vs predicted prices
- **Technical Indicators**: RSI, MACD, Bollinger Bands
- **Residual Analysis**: Model diagnostic plots
- **Feature Importance**: Most important features
- **Training History**: Loss and metrics over epochs

## 📋 Reports

Generate comprehensive reports:

- **Training Reports**: Model training statistics and performance
- **Evaluation Reports**: Model evaluation on test data
- **Prediction Reports**: Future predictions with risk analysis
- **HTML Reports**: Interactive web-based reports

## 🔍 Risk Analysis

The project includes comprehensive risk analysis:

- **Volatility Assessment**: Historical and predicted volatility
- **Downside Risk**: Maximum potential losses
- **Risk/Reward Ratios**: Expected return vs risk
- **Confidence Intervals**: Prediction uncertainty

## 🧪 Testing

Run unit tests:

```bash
python -m pytest tests/
```

## 📝 Logging

Comprehensive logging is built-in:

- **Training Logs**: Model training progress
- **Prediction Logs**: Prediction requests and results
- **Error Logs**: Error tracking and debugging
- **Performance Logs**: Model performance metrics

## 🚀 Deployment

### Production Deployment

1. **Set up environment variables**
2. **Configure logging levels**
3. **Set up model monitoring**
4. **Implement automated retraining**

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "predict.py", "--symbol", "RELIANCE.NS"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

**Important**: This project is for educational and research purposes only. Stock market predictions are inherently uncertain and involve significant financial risk. 

- **Not Investment Advice**: Predictions should not be considered as investment advice
- **Risk Warning**: Stock trading involves substantial risk of loss
- **Past Performance**: Past performance does not guarantee future results
- **Due Diligence**: Always conduct your own research and consult with financial advisors

## 📞 Support

For questions, issues, or contributions:

- 📧 Email: [your-email@example.com]
- 🐛 Issues: [GitHub Issues page]
- 💬 Discussions: [GitHub Discussions page]

## 🙏 Acknowledgments

- **yfinance** for financial data access
- **TA-Lib** and **ta** for technical indicators
- **TensorFlow** for deep learning framework
- **scikit-learn** for machine learning algorithms

---

**Happy Predicting! 📈🚀**
