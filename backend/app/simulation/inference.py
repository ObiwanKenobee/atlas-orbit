"""
Edge AI Inference Service
Trains and serves a lightweight scikit-learn classifier for Earth-observation
feature classification. All data is synthetic — clearly identified as such.
Classes: vegetation, water, urban, cloud
"""
import time
import json
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import joblib

MODEL_PATH = Path(__file__).parent / "earth_obs_model.joblib"
CLASSES = ["vegetation", "water", "urban", "cloud"]
MODEL_VERSION = "1.0.0-synthetic"

# Synthetic feature schema (multispectral-inspired):
# [red, green, blue, nir, swir, ndvi, ndwi, brightness]
FEATURE_NAMES = ["red", "green", "blue", "nir", "swir", "ndvi", "ndwi", "brightness"]


def _generate_synthetic_dataset(n_samples: int = 2000, seed: int = 42) -> tuple:
    """
    Generate synthetic multispectral feature vectors with known class labels.
    NOTE: This is synthetic data for simulation purposes only.
    """
    rng = np.random.RandomState(seed)
    X, y = [], []

    per_class = n_samples // len(CLASSES)
    # Vegetation: high NIR, moderate red, high NDVI
    for _ in range(per_class):
        red = rng.uniform(0.05, 0.15)
        green = rng.uniform(0.10, 0.20)
        blue = rng.uniform(0.05, 0.12)
        nir = rng.uniform(0.40, 0.70)
        swir = rng.uniform(0.10, 0.25)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        brightness = (red + green + blue + nir) / 4
        X.append([red, green, blue, nir, swir, ndvi, ndwi, brightness])
        y.append(0)  # vegetation

    # Water: high NDWI, low NIR, low SWIR
    for _ in range(per_class):
        red = rng.uniform(0.02, 0.08)
        green = rng.uniform(0.05, 0.15)
        blue = rng.uniform(0.10, 0.25)
        nir = rng.uniform(0.02, 0.08)
        swir = rng.uniform(0.01, 0.05)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        brightness = (red + green + blue + nir) / 4
        X.append([red, green, blue, nir, swir, ndvi, ndwi, brightness])
        y.append(1)  # water

    # Urban: high SWIR, moderate all bands, low NDVI
    for _ in range(per_class):
        red = rng.uniform(0.15, 0.35)
        green = rng.uniform(0.12, 0.28)
        blue = rng.uniform(0.10, 0.22)
        nir = rng.uniform(0.15, 0.30)
        swir = rng.uniform(0.20, 0.45)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        brightness = (red + green + blue + nir) / 4
        X.append([red, green, blue, nir, swir, ndvi, ndwi, brightness])
        y.append(2)  # urban

    # Cloud: high brightness, high all bands
    for _ in range(per_class):
        red = rng.uniform(0.60, 0.95)
        green = rng.uniform(0.60, 0.95)
        blue = rng.uniform(0.65, 0.98)
        nir = rng.uniform(0.55, 0.90)
        swir = rng.uniform(0.40, 0.80)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        brightness = (red + green + blue + nir) / 4
        X.append([red, green, blue, nir, swir, ndvi, ndwi, brightness])
        y.append(3)  # cloud

    return np.array(X), np.array(y)


def train_model() -> Pipeline:
    X, y = _generate_synthetic_dataset()
    model = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(n_estimators=50, max_depth=8, random_state=42)),
    ])
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    return model


def load_or_train() -> Pipeline:
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return train_model()


_model: Pipeline | None = None


def get_model() -> Pipeline:
    global _model
    if _model is None:
        _model = load_or_train()
    return _model


def run_inference(features: list[float]) -> dict:
    """
    Run inference on a single feature vector.
    Returns classification result with confidence and latency.
    Execution is local — no external API calls.
    """
    model = get_model()
    start = time.perf_counter()
    X = np.array(features).reshape(1, -1)
    proba = model.predict_proba(X)[0]
    pred_idx = int(np.argmax(proba))
    latency_ms = (time.perf_counter() - start) * 1000

    predicted_class = CLASSES[pred_idx]
    confidence = float(proba[pred_idx])

    # Semantic importance: emergencies (e.g. unusual urban/water patterns) score higher
    importance_map = {"vegetation": 0.4, "water": 0.6, "urban": 0.5, "cloud": 0.3}
    semantic_importance = importance_map[predicted_class] * confidence

    return {
        "predicted_class": predicted_class,
        "confidence": round(confidence, 4),
        "probabilities": {CLASSES[i]: round(float(p), 4) for i, p in enumerate(proba)},
        "inference_latency_ms": round(latency_ms, 3),
        "model_version": MODEL_VERSION,
        "semantic_importance": round(semantic_importance, 4),
        "feature_names": FEATURE_NAMES,
        "data_source": "synthetic_simulation",
    }


def generate_observation_sample(seed: int | None = None) -> dict:
    """Generate a single synthetic Earth-observation feature vector."""
    rng = np.random.RandomState(seed)
    class_idx = rng.randint(0, len(CLASSES))
    X, _ = _generate_synthetic_dataset(n_samples=len(CLASSES) * 10, seed=seed or rng.randint(0, 9999))
    sample = X[class_idx * 10].tolist()
    return {
        "features": [round(f, 4) for f in sample],
        "feature_names": FEATURE_NAMES,
        "data_source": "synthetic_simulation",
    }
