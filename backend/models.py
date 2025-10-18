# backend/models.py
import os
import numpy as np
import tensorflow as tf
import pickle
from sklearn.preprocessing import StandardScaler

MODEL_DIR = os.getenv("MODEL_DIR", os.path.join(os.path.dirname(__file__), "saved_model"))
MODEL_FILE = os.path.join(MODEL_DIR, "health_model")
SCALER_FILE = os.path.join(MODEL_DIR, "scaler.pkl")

# Lazy loaded objects
_loaded_model = None
_loaded_scaler = None

FEATURE_ORDER = [
    "age", "weight", "height",
    "bp_systolic", "bp_diastolic",
    "cholesterol", "glucose"
]

def ensure_model_dir():
    if not os.path.exists(MODEL_DIR):
        os.makedirs(MODEL_DIR, exist_ok=True)

def train_mock_model(save: bool = True):
    """
    Train a simple model on synthetic data and save it.
    Run this once to create a model for local dev.
    """
    ensure_model_dir()

    # synthetic dataset
    N = 5000
    rng = np.random.RandomState(42)
    X = rng.normal(size=(N, len(FEATURE_ORDER)))
    
    # create a synthetic target; feel free to replace with real dataset
    logits = X[:, 0] * 0.03 + X[:, 3] * 0.02 + rng.randn(N) * 0.1
    y = (logits > 0).astype(np.float32)

    # scaler
    scaler = StandardScaler()
    Xs = scaler.fit_transform(X)

    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(len(FEATURE_ORDER),)),
        tf.keras.layers.Dense(64, activation="relu"),
        tf.keras.layers.Dense(32, activation="relu"),
        tf.keras.layers.Dense(1, activation="sigmoid")
    ])
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    model.fit(Xs, y, epochs=6, batch_size=64, validation_split=0.1)

    if save:
        model.save(MODEL_FILE, overwrite=True, include_optimizer=False)
        with open(SCALER_FILE, "wb") as f:
            pickle.dump(scaler, f)
    return model, scaler

def _load_model_and_scaler():
    global _loaded_model, _loaded_scaler
    if _loaded_model is None:
        if not os.path.exists(MODEL_FILE):
            # if model missing, train a mock model (helpful for dev)
            train_mock_model(save=True)
        _loaded_model = tf.keras.models.load_model(MODEL_FILE)
    if _loaded_scaler is None:
        if os.path.exists(SCALER_FILE):
            with open(SCALER_FILE, "rb") as f:
                _loaded_scaler = pickle.load(f)
        else:
            _loaded_scaler = None
    return _loaded_model, _loaded_scaler

def prepare_features(record: dict) -> np.ndarray:
    """Extract features in FEATURE_ORDER from record; missing -> 0.0"""
    feat = []
    for k in FEATURE_ORDER:
        val = record.get(k)
        try:
            feat.append(float(val) if val is not None else 0.0)
        except Exception:
            feat.append(0.0)
    arr = np.array(feat).reshape(1, -1)
    return arr

def predict_risk(record: dict) -> dict:
    """
    Returns a dict: {risk_score: float between 0-1, risk_label: 'Low'/'Moderate'/'High'}
    """
    model, scaler = _load_model_and_scaler()
    x = prepare_features(record)
    if scaler is not None:
        x = scaler.transform(x)
    prob = float(model.predict(x, verbose=0)[0][0])
    if prob >= 0.75:
        label = "High"
    elif prob >= 0.4:
        label = "Moderate"
    else:
        label = "Low"
    return {"risk_score": prob, "risk_label": label}
