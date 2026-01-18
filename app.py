import os
import sys
import pandas as pd
import webview
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from datetime import datetime # Import datetime

# --- Configuration ---
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
STATIC_FOLDER = 'static'
ALLOWED_EXTENSIONS = {'csv', 'json', 'log'}
MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100 MB

# --- Setup Folders ---
# Create necessary directories if they don't exist
for folder in [UPLOAD_FOLDER, OUTPUT_FOLDER, os.path.join(STATIC_FOLDER, 'images')]:
    os.makedirs(folder, exist_ok=True)

# Add the scripts directory to the Python path to allow direct imports
scripts_path = os.path.join(os.path.dirname(__file__), 'scripts')
sys.path.append(scripts_path)

# --- Import ML Pipeline Classes ---
# Import the necessary classes from the user-provided scripts
try:
    from LogIngestion_Preprocessing import LogPreprocessor
    from AttackClassificationModel3 import ImprovedAttackClassificationModel
    from CountAggregationModule1 import AttackCountAggregator
    from CyberAttackPredictor3 import EnhancedCyberAttackPredictor
except ImportError as e:
    logging.error(f"Failed to import a script class: {e}")
    logging.error("Please ensure all script files are in the 'scripts' directory and have the correct names.")
    sys.exit(1)

# --- Flask App Initialization ---
app = Flask(__name__, static_folder=STATIC_FOLDER, template_folder='templates')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.secret_key = 'supersecretkey'  # Necessary for flash messages and session

logging.basicConfig(level=logging.INFO)


# --- Helper Functions ---
def allowed_file(filename):
    """Checks if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_file_path(folder, filename):
    """Constructs a full path to a file in a given folder."""
    return os.path.join(app.config[folder], filename)


# --- Routes ---

@app.route('/')
def overview():
    """Renders the overview page with key metrics from pipeline outputs."""
    metrics = {
        'total_processed': 0,
        'total_classified': 0,
        'total_aggregated': 0,
        'forecast_summary': None,
        'forecast_chart': None,
        'error': None
    }
    try:
        # Check for and read output files to calculate metrics
        processed_log_path = get_file_path('OUTPUT_FOLDER', 'processed_logs2.csv')
        if os.path.exists(processed_log_path):
            metrics['total_processed'] = pd.read_csv(processed_log_path).shape[0]

        classified_path = get_file_path('OUTPUT_FOLDER', 'classified_attacks2.csv')
        if os.path.exists(classified_path):
            metrics['total_classified'] = pd.read_csv(classified_path).shape[0]

        aggregated_path = get_file_path('OUTPUT_FOLDER', 'aggregated_data221/daily_attack_counts223.csv')
        if os.path.exists(aggregated_path):
            metrics['total_aggregated'] = pd.read_csv(aggregated_path)['total_attacks'].sum()

        forecast_path = get_file_path('OUTPUT_FOLDER', 'enhanced_monthly_attack_forecast.csv')
        if os.path.exists(forecast_path):
            metrics['forecast_summary'] = pd.read_csv(forecast_path)

        forecast_chart_path = os.path.join(app.static_folder, 'images', 'prediction_forecast_chart.png')
        if os.path.exists(forecast_chart_path):
            metrics['forecast_chart'] = 'images/prediction_forecast_chart.png'

    except Exception as e:
        metrics['error'] = f"An error occurred while loading overview metrics: {e}"
        logging.error(metrics['error'])

    # Pass the current timestamp to the template
    current_timestamp = datetime.now().timestamp()
    return render_template('overview.html', metrics=metrics, current_timestamp=current_timestamp)


@app.route('/preprocessing', methods=['GET', 'POST'])
def preprocessing():
    """Handles log file uploads and runs the preprocessing script."""
    if request.method == 'POST':
        # Check if files were uploaded
        if 'cowrie_log' not in request.files or 'snort_log' not in request.files:
            flash('Both Cowrie and Snort log files are required.', 'danger')
            return redirect(request.url)

        cowrie_file = request.files['cowrie_log']
        snort_file = request.files['snort_log']

        if cowrie_file.filename == '' or snort_file.filename == '':
            flash('Please select both files to upload.', 'warning')
            return redirect(request.url)

        if cowrie_file and snort_file and allowed_file(cowrie_file.filename) and allowed_file(snort_file.filename):
            # Save uploaded files securely
            cowrie_filename = secure_filename(cowrie_file.filename)
            snort_filename = secure_filename(snort_file.filename)
            cowrie_path = get_file_path('UPLOAD_FOLDER', cowrie_filename)
            snort_path = get_file_path('UPLOAD_FOLDER', snort_filename)
            cowrie_file.save(cowrie_path)
            snort_file.save(snort_path)

            try:
                # Execute the preprocessing logic
                logging.info("Starting log preprocessing...")
                preprocessor = LogPreprocessor()
                processed_df = preprocessor.process_logs(cowrie_path=cowrie_path, snort_path=snort_path)

                if not processed_df.empty:
                    output_path = get_file_path('OUTPUT_FOLDER', 'processed_logs2.csv')
                    preprocessor.save_processed_logs(processed_df, output_path)
                    flash('Preprocessing completed successfully!', 'success')

                    # Prepare results for the template
                    results = {
                        'summary': {
                            'Total logs processed': len(processed_df),
                            'Date range': f"{processed_df['timestamp'].min()} to {processed_df['timestamp'].max()}",
                            'Log sources': processed_df['log_source'].value_counts().to_dict()
                        },
                        'features': list(processed_df.columns),
                        'dataframe_head': processed_df.head(20).to_html(classes='table table-striped', index=False)
                    }
                    return render_template('preprocessing.html', results=results)
                else:
                    flash('Preprocessing resulted in an empty dataset. Check log files.', 'danger')

            except Exception as e:
                logging.error(f"Error during preprocessing: {e}", exc_info=True)
                flash(f'An error occurred during preprocessing: {e}', 'danger')

    return render_template('preprocessing.html', results=None)


@app.route('/classification', methods=['GET', 'POST'])
def classification():
    """Handles uploading processed logs and running the classification model."""
    if request.method == 'POST':
        if 'processed_log' not in request.files:
            flash('Processed log file is required.', 'danger')
            return redirect(request.url)

        log_file = request.files['processed_log']

        if log_file and allowed_file(log_file.filename):
            log_path = get_file_path('UPLOAD_FOLDER', secure_filename(log_file.filename))
            log_file.save(log_path)

            try:
                logging.info("Starting model classification...")
                df = pd.read_csv(log_path)
                classifier = ImprovedAttackClassificationModel()

                # Modify plotting methods to save figures instead of showing them
                def save_cm_plot(cm, class_names, path):
                    import matplotlib.pyplot as plt
                    classifier.plot_confusion_matrix(cm, class_names)
                    plt.savefig(path, bbox_inches='tight')
                    plt.close()

                def save_fi_plot(fi, path):
                    import matplotlib.pyplot as plt
                    classifier.plot_feature_importance(fi)
                    plt.savefig(path, bbox_inches='tight')
                    plt.close()

                # Train the model
                training_results = classifier.train_model(df, use_smote=True, optimize_hyperparameters=False)

                if not training_results:
                    flash('Model training failed. Not enough class diversity in data.', 'danger')
                    return redirect(request.url)

                # Generate and save predictions
                predictions_df = classifier.predict(df)
                predictions_output_path = get_file_path('OUTPUT_FOLDER', 'classified_attacks2.csv')
                predictions_df.to_csv(predictions_output_path, index=False)

                # Save plots
                cm_path = os.path.join(app.static_folder, 'images', 'classification_cm.png')
                fi_path = os.path.join(app.static_folder, 'images', 'classification_fi.png')
                save_cm_plot(training_results['confusion_matrix'], training_results['class_names'], cm_path)
                save_fi_plot(training_results['feature_importance'], fi_path)

                flash('Classification completed successfully!', 'success')

                results = {
                    'accuracy': training_results['accuracy'],
                    'f1_score': training_results['f1_score'],
                    'report': training_results['classification_report'],
                    'cm_chart': 'images/classification_cm.png',
                    'fi_chart': 'images/classification_fi.png',
                    'dataframe_head': predictions_df.head(10).to_html(classes='table table-striped', index=False)
                }
                return render_template('classification.html', results=results)

            except Exception as e:
                logging.error(f"Error during classification: {e}", exc_info=True)
                flash(f'An error occurred during classification: {e}', 'danger')

    return render_template('classification.html', results=None)


@app.route('/aggregation', methods=['GET', 'POST'])
def aggregation():
    """Handles uploading classified attacks and running the aggregation script."""
    if request.method == 'POST':
        if 'classified_log' not in request.files:
            flash('Classified attacks file is required.', 'danger')
            return redirect(request.url)

        log_file = request.files['classified_log']

        if log_file and allowed_file(log_file.filename):
            log_path = get_file_path('UPLOAD_FOLDER', secure_filename(log_file.filename))
            log_file.save(log_path)

            try:
                logging.info("Starting data aggregation...")
                df = pd.read_csv(log_path, low_memory=False)
                aggregator = AttackCountAggregator()

                # Path for the visualization
                trends_chart_path = os.path.join(app.static_folder, 'images', 'aggregation_daily_trends.png')

                # Execute the main aggregation process
                aggregation_results = aggregator.process_all_aggregations(df)

                # Regenerate plot with the correct save path
                aggregator.visualize_daily_trends(aggregation_results['daily_counts'], save_path=trends_chart_path)

                flash('Aggregation completed successfully!', 'success')

                results = {
                    'summary_report': aggregation_results['summary_report'],
                    'trends_chart': 'images/aggregation_daily_trends.png'
                }
                return render_template('aggregation.html', results=results)

            except Exception as e:
                logging.error(f"Error during aggregation: {e}", exc_info=True)
                flash(f'An error occurred during aggregation: {e}', 'danger')

    return render_template('aggregation.html', results=None)


@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    """Handles uploading daily counts and running the prediction script."""
    if request.method == 'POST':
        if 'aggregated_log' not in request.files:
            flash('Aggregated daily counts file is required.', 'danger')
            return redirect(request.url)

        log_file = request.files['aggregated_log']

        if log_file and allowed_file(log_file.filename):
            log_path = get_file_path('UPLOAD_FOLDER', secure_filename(log_file.filename))
            log_file.save(log_path)

            try:
                logging.info("Starting prediction forecasting...")
                df = pd.read_csv(log_path)
                predictor = EnhancedCyberAttackPredictor()

                # --- Modified plotting methods to save figures ---
                def save_performance_plot(path):
                    import matplotlib.pyplot as plt

                    if not predictor.accuracy_metrics:
                        logging.warning("No accuracy metrics available for performance plot")
                        return

                    # Create performance visualization
                    attack_types = list(predictor.accuracy_metrics.keys())
                    metrics = ['MAE', 'RMSE', 'R2', 'MAPE']

                    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
                    axes = axes.flatten()

                    for i, metric in enumerate(metrics):
                        values = [predictor.accuracy_metrics[attack][metric] for attack in attack_types]
                        axes[i].bar(attack_types, values)
                        axes[i].set_title(f'{metric} by Attack Type')
                        axes[i].set_ylabel(metric)
                        axes[i].tick_params(axis='x', rotation=45)

                    plt.tight_layout()
                    plt.savefig(path, bbox_inches='tight', dpi=300)
                    plt.close()

                def save_cm_plot(path):
                    import matplotlib.pyplot as plt
                    import seaborn as sns

                    if not predictor.confusion_matrices:
                        logging.warning("No confusion matrices available for CM plot")
                        return

                    # Create confusion matrix visualization
                    n_attacks = len(predictor.confusion_matrices)
                    fig, axes = plt.subplots(1, n_attacks, figsize=(5 * n_attacks, 4))

                    if n_attacks == 1:
                        axes = [axes]

                    for i, (attack_type, cm) in enumerate(predictor.confusion_matrices.items()):
                        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[i])
                        axes[i].set_title(f'{attack_type}\nConfusion Matrix')
                        axes[i].set_xlabel('Predicted')
                        axes[i].set_ylabel('Actual')

                    plt.tight_layout()
                    plt.savefig(path, bbox_inches='tight', dpi=300)
                    plt.close()

                # --- Modified report generation to return data ---
                def get_accuracy_report_data():
                    report_data = {}
                    for attack_type, metrics in predictor.accuracy_metrics.items():
                        pred_accuracy = 100 - metrics.get('MAPE', 100)
                        report_data[attack_type] = {
                            'MAE': round(metrics.get('MAE', 0), 2),
                            'RMSE': round(metrics.get('RMSE', 0), 2),
                            'R2': round(metrics.get('R2', 0), 3),
                            'MAPE': round(metrics.get('MAPE', 0), 2),
                            'Prediction Accuracy': round(pred_accuracy, 2),
                            'Mean_Actual': round(metrics.get('Mean_Actual', 0), 2),
                            'Mean_Predicted': round(metrics.get('Mean_Predicted', 0), 2)
                        }
                    return report_data

                def get_attack_statistics():
                    """Get attack pattern statistics for display"""
                    stats_data = {}
                    for attack_type, stats in predictor.attack_statistics.items():
                        stats_data[attack_type] = {
                            'Total Attacks': stats.get('total_attacks', 0),
                            'Days with Attacks': f"{stats.get('days_with_attacks', 0)}/{stats.get('total_days', 0)}",
                            'Attack Rate': f"{stats.get('attack_rate', 0) * 100:.1f}%",
                            'Avg Attacks per Attack Day': round(stats.get('mean_attacks_on_attack_days', 0), 2),
                            'Max Attacks in One Day': stats.get('max_attacks', 0)
                        }
                    return stats_data

                # --- Execute Enhanced Prediction Pipeline ---
                predictor.prepare_data_from_aggregated(df, date_col='date', test_size=0.2)
                predictor.train_models()
                predictor.evaluate_models()
                predictor.retrain_on_full_data()
                predictor.generate_realistic_forecasts(periods=30)

                # Get forecast data
                forecast_df = predictor.get_future_predictions(periods=30)

                if forecast_df.empty:
                    flash('No forecast data generated. Please check your input data.', 'warning')
                    return render_template('prediction.html', results=None)

                # Export forecasts
                forecast_output_path = get_file_path('OUTPUT_FOLDER', 'enhanced_monthly_attack_forecast.csv')
                predictor.export_enhanced_forecasts_to_csv(forecast_output_path)

                # Ensure static image directories exist
                os.makedirs(os.path.join(app.static_folder, 'images'), exist_ok=True)

                # Save plots
                perf_chart_path = os.path.join(app.static_folder, 'images', 'prediction_performance.png')
                cm_chart_path = os.path.join(app.static_folder, 'images', 'prediction_cm.png')
                save_performance_plot(perf_chart_path)
                save_cm_plot(cm_chart_path)

                # Generate a main forecast chart for the overview page
                forecast_chart_path = os.path.join(app.static_folder, 'images', 'prediction_forecast_chart.png')
                import matplotlib.pyplot as plt

                plt.figure(figsize=(12, 8))
                colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']

                for i, attack_type in enumerate(forecast_df['attack_type'].unique()):
                    subset = forecast_df[forecast_df['attack_type'] == attack_type]
                    color = colors[i % len(colors)]

                    plt.plot(pd.to_datetime(subset['ds']), subset['predicted_count'],
                             label=attack_type, marker='o', linestyle='--',
                             color=color, linewidth=2, markersize=4)

                    # Add confidence bands
                    plt.fill_between(pd.to_datetime(subset['ds']),
                                     subset['lower_bound'], subset['upper_bound'],
                                     alpha=0.2, color=color)

                plt.title('30-Day Enhanced Cyber Attack Forecast', fontsize=16, fontweight='bold')
                plt.xlabel('Date', fontsize=12)
                plt.ylabel('Predicted Attack Count', fontsize=12)
                plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
                plt.grid(True, alpha=0.3)
                plt.xticks(rotation=45)
                plt.tight_layout()
                plt.savefig(forecast_chart_path, bbox_inches='tight', dpi=300)
                plt.close()

                flash('Enhanced prediction completed successfully!', 'success')

                # Calculate additional insights
                total_predicted = int(forecast_df['predicted_count'].sum())
                high_risk_days = forecast_df.nlargest(5, 'predicted_count')[
                    ['ds', 'attack_type', 'predicted_count', 'lower_bound', 'upper_bound']
                ].to_dict('records')

                # Format dates in high risk days
                for day in high_risk_days:
                    if isinstance(day['ds'], str):
                        day['ds'] = pd.to_datetime(day['ds']).strftime('%Y-%m-%d')
                    else:
                        day['ds'] = day['ds'].strftime('%Y-%m-%d')

                attack_type_totals = forecast_df.groupby('attack_type')['predicted_count'].sum().to_dict()

                # Convert forecast_df dates to strings for HTML display
                forecast_df_display = forecast_df.copy()
                forecast_df_display['ds'] = pd.to_datetime(forecast_df_display['ds']).dt.strftime('%Y-%m-%d')

                # Prepare results for the template
                results = {
                    'total_predicted': total_predicted,
                    'period': f"{forecast_df['ds'].min().strftime('%Y-%m-%d') if hasattr(forecast_df['ds'].min(), 'strftime') else str(forecast_df['ds'].min())} to {forecast_df['ds'].max().strftime('%Y-%m-%d') if hasattr(forecast_df['ds'].max(), 'strftime') else str(forecast_df['ds'].max())}",
                    'high_risk_days': high_risk_days,
                    'attack_types': attack_type_totals,
                    'forecast_table': forecast_df_display.to_html(classes='table table-striped table-hover',
                                                                  index=False),
                    'performance_chart': 'images/prediction_performance.png',
                    'cm_chart': 'images/prediction_cm.png',
                    'forecast_chart': 'images/prediction_forecast_chart.png',
                    'accuracy_report': get_accuracy_report_data(),
                    'attack_statistics': get_attack_statistics(),
                    'model_info': {
                        'attack_types_analyzed': len(predictor.attack_types),
                        'forecast_periods': 30,
                        'model_type': 'Enhanced Prophet with Adaptive Parameters',
                        'uncertainty_included': True
                    }
                }

                return render_template('prediction.html', results=results)

            except Exception as e:
                logging.error(f"Error during prediction: {e}", exc_info=True)
                flash(f'An error occurred during prediction: {str(e)}', 'danger')

    return render_template('prediction.html', results=None)

# --- Main Execution ---
if __name__ == '__main__':
    # Using pywebview to create a desktop application window
    # The Flask app runs in a separate thread
    window = webview.create_window(
        'Cyber Attack Prediction Dashboard',
        app,
        width=1280,
        height=800,
        resizable=True
    )
    webview.start()