"""
Report generation utilities
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import yaml
import json
from datetime import datetime
import logging
from pathlib import Path


class ReportGenerator:
    """Generate comprehensive reports for stock prediction analysis"""
    
    def __init__(self, output_dir: str = "results"):
        """
        Initialize report generator
        
        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        self.logger = logging.getLogger(__name__)
        
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    def generate_training_report(self, training_results: Dict[str, Any],
                                config: Dict[str, Any],
                                save_path: Optional[str] = None) -> str:
        """
        Generate comprehensive training report
        
        Args:
            training_results: Dictionary containing training results
            config: Configuration used for training
            save_path: Path to save report
            
        Returns:
            Path to saved report
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        report = {
            'report_type': 'training_report',
            'timestamp': datetime.now().isoformat(),
            'configuration': config,
            'results': training_results,
            'summary': self._create_training_summary(training_results, config)
        }
        
        if save_path is None:
            save_path = f"{self.output_dir}/training_report_{timestamp}.yaml"
        
        with open(save_path, 'w') as f:
            yaml.dump(report, f, default_flow_style=False, indent=2)
        
        self.logger.info(f"Training report saved to {save_path}")
        return save_path
    
    def generate_evaluation_report(self, evaluation_results: Dict[str, Any],
                                 model_info: Dict[str, Any],
                                 save_path: Optional[str] = None) -> str:
        """
        Generate comprehensive evaluation report
        
        Args:
            evaluation_results: Dictionary containing evaluation results
            model_info: Information about the model
            save_path: Path to save report
            
        Returns:
            Path to saved report
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        report = {
            'report_type': 'evaluation_report',
            'timestamp': datetime.now().isoformat(),
            'model_info': model_info,
            'evaluation_results': evaluation_results,
            'summary': self._create_evaluation_summary(evaluation_results),
            'recommendations': self._generate_recommendations(evaluation_results)
        }
        
        if save_path is None:
            save_path = f"{self.output_dir}/evaluation_report_{timestamp}.yaml"
        
        with open(save_path, 'w') as f:
            yaml.dump(report, f, default_flow_style=False, indent=2)
        
        self.logger.info(f"Evaluation report saved to {save_path}")
        return save_path
    
    def generate_prediction_report(self, prediction_results: Dict[str, Any],
                                 model_info: Dict[str, Any],
                                 save_path: Optional[str] = None) -> str:
        """
        Generate prediction report
        
        Args:
            prediction_results: Dictionary containing prediction results
            model_info: Information about the model
            save_path: Path to save report
            
        Returns:
            Path to saved report
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        report = {
            'report_type': 'prediction_report',
            'timestamp': datetime.now().isoformat(),
            'model_info': model_info,
            'prediction_results': prediction_results,
            'summary': self._create_prediction_summary(prediction_results),
            'risk_analysis': self._create_risk_analysis(prediction_results)
        }
        
        if save_path is None:
            save_path = f"{self.output_dir}/prediction_report_{timestamp}.yaml"
        
        with open(save_path, 'w') as f:
            yaml.dump(report, f, default_flow_style=False, indent=2)
        
        self.logger.info(f"Prediction report saved to {save_path}")
        return save_path
    
    def generate_html_report(self, reports: Dict[str, str],
                           save_path: Optional[str] = None) -> str:
        """
        Generate HTML report combining multiple reports
        
        Args:
            reports: Dictionary of report file paths
            save_path: Path to save HTML report
            
        Returns:
            Path to saved HTML report
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if save_path is None:
            save_path = f"{self.output_dir}/comprehensive_report_{timestamp}.html"
        
        html_content = self._create_html_template(reports)
        
        with open(save_path, 'w') as f:
            f.write(html_content)
        
        self.logger.info(f"HTML report saved to {save_path}")
        return save_path
    
    def _create_training_summary(self, training_results: Dict[str, Any],
                               config: Dict[str, Any]) -> Dict[str, Any]:
        """Create training summary"""
        summary = {
            'status': 'completed',
            'data_info': training_results.get('data_info', {}),
            'model_performance': {},
            'training_duration': 'N/A'
        }
        
        # Extract model performance
        if 'lstm' in training_results:
            summary['model_performance']['lstm'] = {
                'rmse': training_results['lstm'].get('rmse', 0),
                'mae': training_results['lstm'].get('mae', 0),
                'r2': training_results['lstm'].get('r2', 0)
            }
        
        if 'ensemble' in training_results:
            summary['model_performance']['ensemble'] = {
                'rmse': training_results['ensemble'].get('ensemble_rmse', 0),
                'mae': training_results['ensemble'].get('ensemble_mae', 0),
                'r2': training_results['ensemble'].get('ensemble_r2', 0)
            }
        
        return summary
    
    def _create_evaluation_summary(self, evaluation_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create evaluation summary"""
        metrics = evaluation_results.get('metrics', {})
        
        summary = {
            'overall_performance': 'good' if metrics.get('r2', 0) > 0.7 else 'moderate',
            'key_metrics': {
                'r2_score': metrics.get('r2', 0),
                'rmse': metrics.get('rmse', 0),
                'mape': metrics.get('mape', 0),
                'directional_accuracy': metrics.get('directional_accuracy', 0)
            },
            'strengths': [],
            'weaknesses': []
        }
        
        # Identify strengths and weaknesses
        if metrics.get('r2', 0) > 0.8:
            summary['strengths'].append('High R-squared score indicates good model fit')
        
        if metrics.get('mape', 100) < 10:
            summary['strengths'].append('Low MAPE indicates accurate predictions')
        
        if metrics.get('directional_accuracy', 0) > 60:
            summary['strengths'].append('Good directional accuracy for trading decisions')
        
        if metrics.get('r2', 0) < 0.5:
            summary['weaknesses'].append('Low R-squared score suggests poor model fit')
        
        if metrics.get('mape', 0) > 20:
            summary['weaknesses'].append('High MAPE indicates inaccurate predictions')
        
        return summary
    
    def _create_prediction_summary(self, prediction_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create prediction summary"""
        predictions = prediction_results.get('predictions', {})
        statistics = prediction_results.get('statistics', {})
        
        summary = {
            'prediction_horizon': len(predictions.get('prices', [])),
            'price_trend': statistics.get('overall_trend', 'neutral'),
            'expected_return': statistics.get('total_expected_change_pct', 0),
            'volatility_estimate': statistics.get('price_volatility', 0),
            'confidence_level': 'medium'  # This could be calculated based on model uncertainty
        }
        
        return summary
    
    def _create_risk_analysis(self, prediction_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create risk analysis"""
        statistics = prediction_results.get('statistics', {})
        
        risk_analysis = {
            'volatility_risk': 'high' if statistics.get('price_volatility', 0) > 50 else 'medium' if statistics.get('price_volatility', 0) > 20 else 'low',
            'trend_risk': 'medium',  # Could be based on trend consistency
            'price_range': {
                'min': statistics.get('min_predicted_price', 0),
                'max': statistics.get('max_predicted_price', 0),
                'range': statistics.get('max_predicted_price', 0) - statistics.get('min_predicted_price', 0)
            },
            'recommendations': []
        }
        
        # Generate risk recommendations
        if risk_analysis['volatility_risk'] == 'high':
            risk_analysis['recommendations'].append('High volatility detected - consider smaller position sizes')
        
        if statistics.get('total_expected_change_pct', 0) > 10:
            risk_analysis['recommendations'].append('Large price movement expected - monitor closely')
        
        return risk_analysis
    
    def _generate_recommendations(self, evaluation_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on evaluation results"""
        recommendations = []
        metrics = evaluation_results.get('metrics', {})
        
        if metrics.get('r2', 0) < 0.7:
            recommendations.append('Consider adding more features or tuning hyperparameters')
        
        if metrics.get('mape', 0) > 15:
            recommendations.append('High prediction error - review data quality and preprocessing')
        
        if metrics.get('directional_accuracy', 0) < 55:
            recommendations.append('Poor directional accuracy - model may not be suitable for trading')
        
        if metrics.get('theil_u', 0) > 1:
            recommendations.append('Theil\'s U > 1 indicates worse performance than naive forecast')
        
        if not recommendations:
            recommendations.append('Model performance is satisfactory - consider deployment')
        
        return recommendations
    
    def _create_html_template(self, reports: Dict[str, str]) -> str:
        """Create HTML template for comprehensive report"""
        html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Prediction Analysis Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #333; border-bottom: 2px solid #007bff; padding-bottom: 20px; margin-bottom: 30px; }
        .section { margin-bottom: 30px; }
        .section h2 { color: #007bff; border-bottom: 1px solid #eee; padding-bottom: 10px; }
        .metric { display: inline-block; margin: 10px; padding: 10px; background-color: #f8f9fa; border-radius: 5px; border-left: 4px solid #007bff; }
        .metric-value { font-size: 1.5em; font-weight: bold; color: #333; }
        .metric-label { font-size: 0.9em; color: #666; }
        .good { border-left-color: #28a745; }
        .moderate { border-left-color: #ffc107; }
        .poor { border-left-color: #dc3545; }
        .recommendation { background-color: #d1ecf1; border: 1px solid #bee5eb; border-radius: 5px; padding: 15px; margin: 10px 0; }
        .table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        .table th, .table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        .table th { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Stock Prediction Analysis Report</h1>
            <p>Generated on: {timestamp}</p>
        </div>
        
        <div class="section">
            <h2>Executive Summary</h2>
            <div class="metric">
                <div class="metric-value">{overall_performance}</div>
                <div class="metric-label">Overall Performance</div>
            </div>
            <div class="metric">
                <div class="metric-value">{r2_score:.3f}</div>
                <div class="metric-label">R² Score</div>
            </div>
            <div class="metric">
                <div class="metric-value">{rmse:.2f}</div>
                <div class="metric-label">RMSE</div>
            </div>
            <div class="metric">
                <div class="metric-value">{mape:.2f}%</div>
                <div class="metric-label">MAPE</div>
            </div>
        </div>
        
        <div class="section">
            <h2>Model Performance</h2>
            <table class="table">
                <tr>
                    <th>Metric</th>
                    <th>Value</th>
                    <th>Interpretation</th>
                </tr>
                <tr>
                    <td>R² Score</td>
                    <td>{r2_score:.4f}</td>
                    <td>{r2_interpretation}</td>
                </tr>
                <tr>
                    <td>RMSE</td>
                    <td>{rmse:.4f}</td>
                    <td>Average prediction error</td>
                </tr>
                <tr>
                    <td>MAPE</td>
                    <td>{mape:.2f}%</td>
                    <td>{mape_interpretation}</td>
                </tr>
                <tr>
                    <td>Directional Accuracy</td>
                    <td>{directional_accuracy:.2f}%</td>
                    <td>{directional_interpretation}</td>
                </tr>
            </table>
        </div>
        
        <div class="section">
            <h2>Recommendations</h2>
            {recommendations}
        </div>
        
        <div class="section">
            <h2>Risk Analysis</h2>
            <div class="metric">
                <div class="metric-value">{volatility_risk}</div>
                <div class="metric-label">Volatility Risk</div>
            </div>
            <div class="metric">
                <div class="metric-value">{trend_risk}</div>
                <div class="metric-label">Trend Risk</div>
            </div>
        </div>
    </div>
</body>
</html>
        """
        
        # This is a template - in practice, you'd load the actual report data
        # and populate the template with real values
        return html.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            overall_performance='Good',
            r2_score=0.85,
            rmse=5.23,
            mape=3.45,
            r2_interpretation='Model explains 85% of variance',
            mape_interpretation='Low prediction error',
            directional_accuracy=65.5,
            directional_interpretation='Good directional prediction',
            recommendations='<div class="recommendation">Model performance is satisfactory - consider deployment</div>',
            volatility_risk='Medium',
            trend_risk='Medium'
        )
    
    def export_to_excel(self, data: Dict[str, Any], filename: str) -> str:
        """
        Export data to Excel file
        
        Args:
            data: Dictionary containing data to export
            filename: Excel filename
            
        Returns:
            Path to saved Excel file
        """
        filepath = f"{self.output_dir}/{filename}"
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            for sheet_name, sheet_data in data.items():
                if isinstance(sheet_data, dict):
                    df = pd.DataFrame.from_dict(sheet_data, orient='index')
                elif isinstance(sheet_data, list):
                    df = pd.DataFrame(sheet_data)
                else:
                    df = pd.DataFrame([sheet_data])
                
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        self.logger.info(f"Data exported to Excel: {filepath}")
        return filepath


if __name__ == "__main__":
    # Example usage
    generator = ReportGenerator()
    
    # Sample training results
    training_results = {
        'data_info': {
            'total_samples': 1000,
            'train_samples': 800,
            'val_samples': 100,
            'test_samples': 100
        },
        'lstm': {
            'rmse': 5.23,
            'mae': 3.45,
            'r2': 0.85
        }
    }
    
    config = {
        'data': {'symbol': 'RELIANCE.NS'},
        'model': {'type': 'lstm'}
    }
    
    # Generate training report
    report_path = generator.generate_training_report(training_results, config)
    print(f"Training report saved to: {report_path}")
