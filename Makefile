# Makefile for Stock AI Predictor

.PHONY: help install setup test train predict evaluate clean lint format docs

# Default target
help:
	@echo "Stock AI Predictor - Available commands:"
	@echo ""
	@echo "  setup      - Set up the project environment"
	@echo "  install    - Install dependencies"
	@echo "  test       - Run tests"
	@echo "  train      - Train models"
	@echo "  predict    - Make predictions"
	@echo "  evaluate   - Evaluate models"
	@echo "  clean      - Clean generated files"
	@echo "  lint       - Run linting"
	@echo "  format     - Format code"
	@echo "  docs       - Generate documentation"

# Setup project
setup:
	@echo "Setting up Stock AI Predictor..."
	python -m venv venv
	@echo "Virtual environment created. Activate it with:"
	@echo "  Windows: venv\\Scripts\\activate"
	@echo "  macOS/Linux: source venv/bin/activate"
	@echo "Then run: make install"

# Install dependencies
install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt
	pip install -e .
	@echo "Dependencies installed successfully!"

# Run tests
test:
	@echo "Running tests..."
	python -m pytest tests/ -v --tb=short

# Train models
train:
	@echo "Training models..."
	python train.py --config configs/training_config.yaml --model-type both

# Make predictions
predict:
	@echo "Making predictions..."
	python predict.py --symbol RELIANCE.NS --model-type lstm --days 5 --save-report

# Evaluate models
evaluate:
	@echo "Evaluating models..."
	python evaluate.py --symbol RELIANCE.NS --model-type lstm --save-plots --save-report

# Clean generated files
clean:
	@echo "Cleaning generated files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.pyd" -delete
	find . -type f -name ".coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	@echo "Clean completed!"

# Run linting
lint:
	@echo "Running linting..."
	flake8 src/ tests/ --max-line-length=100 --ignore=E203,W503
	@echo "Linting completed!"

# Format code
format:
	@echo "Formatting code..."
	black src/ tests/ --line-length=100
	@echo "Code formatted!"

# Generate documentation
docs:
	@echo "Generating documentation..."
	@echo "Documentation available in README.md and Jupyter notebooks"

# Development setup
dev-setup: setup install
	@echo "Development environment setup complete!"
	@echo "Activate virtual environment and run: make test"

# Production setup
prod-setup: install
	@echo "Production environment setup complete!"

# Quick demo
demo: train predict
	@echo "Demo completed! Check results/ directory for outputs."

# Full pipeline
pipeline: train predict evaluate
	@echo "Full pipeline completed!"

# Check environment
check:
	@echo "Checking environment..."
	python --version
	pip --version
	@echo "Environment check completed!"

# Install development dependencies
install-dev:
	@echo "Installing development dependencies..."
	pip install -r requirements.txt
	pip install pytest black flake8 jupyter
	@echo "Development dependencies installed!"

# Run Jupyter notebooks
notebooks:
	@echo "Starting Jupyter notebooks..."
	jupyter notebook notebooks/

# Data validation
validate-data:
	@echo "Validating data..."
	python -c "
from src.data import NSEDataCollector
collector = NSEDataCollector()
data = collector.get_stock_data('RELIANCE.NS', period='1mo')
if data.empty:
    print('ERROR: No data available')
    exit(1)
else:
    print('Data validation passed!')
"

# Model validation
validate-models:
	@echo "Validating models..."
	python -c "
import os
if not os.path.exists('models/best_lstm_model.h5'):
    print('ERROR: No trained model found. Run: make train')
    exit(1)
else:
    print('Model validation passed!')
"

# Backup results
backup:
	@echo "Backing up results..."
	mkdir -p backups
	cp -r results/ backups/results_$(shell date +%Y%m%d_%H%M%S)/
	cp -r models/ backups/models_$(shell date +%Y%m%d_%H%M%S)/
	@echo "Backup completed!"

# Performance benchmark
benchmark:
	@echo "Running performance benchmark..."
	time python predict.py --symbol RELIANCE.NS --model-type lstm --days 1
	@echo "Benchmark completed!"

# Security check
security:
	@echo "Running security check..."
	pip install safety
	safety check
	@echo "Security check completed!"
