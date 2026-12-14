import pandas as pd
import joblib
import os

# =========================
# Paths
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "burst_time_predictor.joblib")
SCALER_PATH = os.path.join(BASE_DIR, "feature_scaler.joblib")

# =========================
# Feature Contract
# =========================
FEATURE_NAMES = [
    'io_write_bytes',
    'num_ctx_switches_voluntary',
    'cpu_percent',
    'io_read_bytes',
    'io_read_count',
    'io_write_count'
]

# =========================
# Load model ONCE
# =========================
try:
    rf_model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
except Exception as e:
    raise RuntimeError(f"Failed to load ML artifacts: {str(e)}")

# =========================
# Prediction Function
# =========================
def predict_burst_time(process_features):
    """
    Predict CPU burst time for a single process.
    process_features: list of features in FEATURE_NAMES order
    return: float (predicted burst time)
    """

    if len(process_features) != len(FEATURE_NAMES):
        raise ValueError("Incorrect number of features provided")

    features_df = pd.DataFrame(
        [process_features],
        columns=FEATURE_NAMES
    )
    
    scaled_features = scaler.transform(features_df)

    predicted_burst = rf_model.predict(scaled_features)[0]
    print(f"Predicted burst time: {predicted_burst}")
    return float(predicted_burst)
