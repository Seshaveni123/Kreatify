import math
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except Exception:
    HAS_XGB = False


CATEGORIES = ["Education", "Finance", "Beauty", "Tech", "Fashion", "Fitness", "Food", "Travel", "Lifestyle", "Other"]
MEDIA_TYPES = ["REEL", "IMAGE", "CAROUSEL_ALBUM", "STORY"]


def _build_feature_matrix(posts_data, vectorizer=None, fit_vectorizer=False):
    captions = [p.get("caption", "") for p in posts_data]
    if vectorizer is None:
        vectorizer = TfidfVectorizer(max_features=12, stop_words="english")
    if fit_vectorizer:
        try:
            tfidf = vectorizer.fit_transform(captions).toarray()
        except ValueError:
            tfidf = np.zeros((len(posts_data), 1))
    else:
        try:
            tfidf = vectorizer.transform(captions).toarray()
        except Exception:
            tfidf = np.zeros((len(posts_data), 1))

    num_rows = []
    for p in posts_data:
        cat_idx = CATEGORIES.index(p.get("category", "Other")) if p.get("category") in CATEGORIES else len(CATEGORIES) - 1
        m_idx = MEDIA_TYPES.index(p.get("media_type", "REEL")) if p.get("media_type") in MEDIA_TYPES else 0
        num_rows.append(
            [
                float(p.get("duration_seconds", 30)),
                float(len(p.get("hashtags", []))),
                float(len(p.get("caption", ""))),
                float(cat_idx),
                float(m_idx),
                float(p.get("hour_of_day", 18)),
                float(p.get("trend_score", 70)),
            ]
        )
    X_num = np.array(num_rows, dtype=float)
    X = np.hstack([X_num, tfidf]) if tfidf.shape[1] > 0 else X_num
    return X, vectorizer


def train_and_evaluate(posts_data, algorithm: str = "xgboost"):
    """
    Train a performance predictor using strict chronological split (first 75% train, last 25% test)
    to prevent temporal data leakage. Returns (model, vectorizer, metrics_dict) or (None, None, status_dict).
    """
    if len(posts_data) < 6:
        return None, None, {
            "status": "experimental_insufficient_data",
            "sample_count": len(posts_data),
            "min_required": 6,
            "mae": None,
            "rmse": None,
            "r2": None,
            "message": "At least 6 historical posts with metrics are required for chronological train/test validation.",
        }

    # Chronological order (oldest -> newest)
    ordered = sorted(posts_data, key=lambda x: x["published_at"])
    split_idx = max(4, int(len(ordered) * 0.75))
    train_data = ordered[:split_idx]
    test_data = ordered[split_idx:]
    if not test_data:
        test_data = ordered[-2:]
        train_data = ordered[:-2]

    X_train, vectorizer = _build_feature_matrix(train_data, fit_vectorizer=True)
    y_train = np.array([float(p["views"]) for p in train_data])

    X_test, _ = _build_feature_matrix(test_data, vectorizer=vectorizer, fit_vectorizer=False)
    y_test = np.array([float(p["views"]) for p in test_data])

    if algorithm == "xgboost" and HAS_XGB:
        model = XGBRegressor(n_estimators=40, max_depth=3, learning_rate=0.1, random_state=42)
        algo_name = "xgboost"
    else:
        model = RandomForestRegressor(n_estimators=50, max_depth=4, random_state=42)
        algo_name = "random_forest"

    model.fit(X_train, y_train)
    preds = model.predict(X_test)

    mae = round(float(mean_absolute_error(y_test, preds)), 2)
    rmse = round(float(math.sqrt(mean_squared_error(y_test, preds))), 2)
    r2 = round(float(r2_score(y_test, preds)), 4) if len(y_test) >= 2 else None

    return model, vectorizer, {
        "status": "trained",
        "algorithm": algo_name,
        "train_count": len(train_data),
        "test_count": len(test_data),
        "mae": mae,
        "rmse": rmse,
        "r2": r2,
    }


def predict_post_performance(posts_data, candidate: dict, algorithm: str = "xgboost"):
    model, vectorizer, eval_info = train_and_evaluate(posts_data, algorithm=algorithm)
    if model is None:
        # Honest fallback: baseline median without fabricating ML accuracy
        views_list = [float(p["views"]) for p in posts_data]
        eng_list = [float(p["engagement_rate"]) for p in posts_data]
        baseline_views = int(np.median(views_list)) if views_list else 0
        baseline_eng = round(float(np.median(eng_list)), 2) if eng_list else 0.0
        return {
            "status": "experimental_insufficient_data",
            "predicted_views": baseline_views,
            "prediction_interval": [int(baseline_views * 0.6), int(baseline_views * 1.4)] if baseline_views else [0, 0],
            "expected_engagement_rate": baseline_eng,
            "exceed_baseline_probability": None,
            "evaluation": eval_info,
            "limitations": "Insufficient historical posts (< 6) for trained ML model; showing historical median baseline only.",
        }

    X_cand, _ = _build_feature_matrix([candidate], vectorizer=vectorizer, fit_vectorizer=False)
    pred_views = max(0, int(round(float(model.predict(X_cand)[0]))))
    mae = eval_info["mae"] or int(pred_views * 0.2)
    low = max(0, int(pred_views - mae))
    high = int(pred_views + mae)

    hist_median_views = float(np.median([p["views"] for p in posts_data]))
    hist_median_eng = float(np.median([p["engagement_rate"] for p in posts_data]))
    ratio = pred_views / max(hist_median_views, 1.0)
    est_eng = round(min(25.0, max(0.5, hist_median_eng * (0.85 + 0.15 * ratio))), 2)

    return {
        "status": "trained",
        "predicted_views": pred_views,
        "prediction_interval": [low, high],
        "expected_engagement_rate": est_eng,
        "relative_to_baseline": round(ratio, 2),
        "exceed_baseline_probability": round(min(0.95, max(0.05, 0.5 + (ratio - 1.0) * 0.35)), 2),
        "evaluation": eval_info,
        "limitations": "Predictions reflect historical workspace patterns and do not account for sudden platform algorithm shifts.",
    }
