import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# =========================
# Paths
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")

DATA_PATH = os.path.join(DATA_DIR, "process_data.csv")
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
# Load Dataset
# =========================
df = pd.read_csv(DATA_PATH)

X = df[FEATURE_NAMES].fillna(0)
y = df['cpu_times_user'] + df['cpu_times_system']

# =========================
# Scaling
# =========================
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# =========================
# Train-Test Split
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)

# =========================
# Train Model
# =========================
rf_model = RandomForestRegressor(
    n_estimators=100,
    min_samples_split=5,
    min_samples_leaf=2,
    n_jobs=-1,
    random_state=42
)

rf_model.fit(X_train, y_train)

# =========================
# Evaluate
# =========================
y_pred = rf_model.predict(X_test)

print("Random Forest Results")
print(f"MAE: {mean_absolute_error(y_test, y_pred):.4f}")
print(f"MSE: {mean_squared_error(y_test, y_pred):.4f}")
print(f"R2:  {r2_score(y_test, y_pred):.4f}")
print("Burst time range:", y.min(), "to", y.max())

# =========================
# Save Artifacts
# =========================
joblib.dump(rf_model, MODEL_PATH)
joblib.dump(scaler, SCALER_PATH)

print("\nModel and scaler saved successfully!")
