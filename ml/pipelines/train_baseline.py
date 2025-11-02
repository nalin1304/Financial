#!/usr/bin/env python3
"""
GramAdvisor ML Training Pipeline - Baseline LightGBM Ranker
===========================================================

Trains a product recommendation ranker using LightGBM.

Usage:
    python train_baseline.py --data data/synthetic/100k_users.parquet --output models/

Features:
    - User demographics (age, gender, district, income_cadence)
    - Financial features (income_mean, income_variance, savings_ratio)
    - Behavioral features (transaction_frequency, session_count_30d)
    - Contextual features (seasonality_index, district_tier)

Model:
    - LightGBM Ranker with NDCG optimization
    - Hyperparameters: See HYPERPARAMS constant
    - Target: product_relevance_score (0-1)

Reproducibility:
    - Fixed random seed: 42
    - Dataset hash logged to MLflow
    - Model artifacts saved to MinIO via MLflow
"""

import argparse
import hashlib
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple

import lightgbm as lgb
import mlflow
import mlflow.lightgbm
import numpy as np
import pandas as pd
from sklearn.metrics import ndcg_score, roc_auc_score
from sklearn.model_selection import train_test_split

# =============================================================================
# CONFIGURATION
# =============================================================================
RANDOM_SEED = 42
HYPERPARAMS = {
    "objective": "lambdarank",
    "metric": "ndcg",
    "ndcg_eval_at": [3, 5, 10],
    "num_boost_round": 1200,
    "learning_rate": 0.03,
    "max_depth": 10,
    "num_leaves": 31,
    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq": 5,
    "min_data_in_leaf": 50,
    "lambda_l1": 0.1,
    "lambda_l2": 0.2,
    "early_stopping_rounds": 50,
    "verbose": 10,
    "seed": RANDOM_SEED,
}

FEATURE_COLS = [
    # Demographics
    "age",
    "gender_encoded",
    "district_tier",
    # Income
    "income_mean",
    "income_variance",
    "income_cadence_encoded",
    "seasonality_index",
    # Savings
    "savings_ratio",
    "avg_transaction_amount",
    "transaction_frequency",
    # Behavioral
    "session_count_30d",
    "days_since_onboard",
    "goal_completion_rate",
    # Product features
    "product_type_encoded",
    "product_interest_rate",
    "product_tenor_months",
    "product_min_amount",
    # Interactions
    "income_x_min_amount",
    "savings_ratio_x_interest",
]

TARGET_COL = "relevance_score"
GROUP_COL = "user_id"

# =============================================================================
# LOGGING SETUP
# =============================================================================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

# =============================================================================
# SET RANDOM SEEDS
# =============================================================================
np.random.seed(RANDOM_SEED)


def compute_dataset_hash(df: pd.DataFrame) -> str:
    """Compute SHA-256 hash of dataset for versioning."""
    data_str = df.to_csv(index=False)
    return hashlib.sha256(data_str.encode()).hexdigest()


def load_and_prepare_data(data_path: str) -> pd.DataFrame:
    """Load synthetic dataset and prepare features."""
    logger.info(f"Loading data from {data_path}")
    df = pd.read_parquet(data_path)

    logger.info(f"Loaded {len(df)} rows, {len(df['user_id'].unique())} unique users")

    # Encode categorical features
    df["gender_encoded"] = df["gender"].map({"male": 0, "female": 1, "other": 2})
    df["income_cadence_encoded"] = df["income_cadence"].map(
        {"daily": 0, "weekly": 1, "monthly": 2, "seasonal": 3}
    )
    df["product_type_encoded"] = df["product_type"].map(
        {"savings": 0, "fd": 1, "rd": 2, "insurance": 3, "pension": 4}
    )

    # Feature engineering
    df["income_x_min_amount"] = df["income_mean"] * df["product_min_amount"]
    df["savings_ratio_x_interest"] = (
        df["savings_ratio"] * df["product_interest_rate"]
    )

    # Fill missing values
    df[FEATURE_COLS] = df[FEATURE_COLS].fillna(0)

    logger.info(f"Prepared {len(FEATURE_COLS)} features")
    return df


def create_train_test_split(
    df: pd.DataFrame, test_size: float = 0.2
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Split data by users to avoid leakage."""
    unique_users = df[GROUP_COL].unique()
    train_users, test_users = train_test_split(
        unique_users, test_size=test_size, random_state=RANDOM_SEED
    )

    train_df = df[df[GROUP_COL].isin(train_users)].copy()
    test_df = df[df[GROUP_COL].isin(test_users)].copy()

    logger.info(
        f"Train: {len(train_df)} rows, {len(train_users)} users | "
        f"Test: {len(test_df)} rows, {len(test_users)} users"
    )

    return train_df, test_df


def create_lgb_dataset(df: pd.DataFrame) -> lgb.Dataset:
    """Create LightGBM Dataset with group information for ranking."""
    # Group sizes (number of products per user)
    group_sizes = df.groupby(GROUP_COL).size().values

    X = df[FEATURE_COLS].values
    y = df[TARGET_COL].values

    dataset = lgb.Dataset(X, label=y, group=group_sizes, free_raw_data=False)
    return dataset


def train_model(
    train_dataset: lgb.Dataset, valid_dataset: lgb.Dataset
) -> lgb.Booster:
    """Train LightGBM ranker."""
    logger.info("Training LightGBM model...")

    model = lgb.train(
        params=HYPERPARAMS,
        train_set=train_dataset,
        valid_sets=[train_dataset, valid_dataset],
        valid_names=["train", "valid"],
        callbacks=[
            lgb.early_stopping(stopping_rounds=HYPERPARAMS["early_stopping_rounds"]),
            lgb.log_evaluation(period=50),
        ],
    )

    logger.info(f"Training completed. Best iteration: {model.best_iteration}")
    return model


def evaluate_model(model: lgb.Booster, df: pd.DataFrame) -> Dict[str, float]:
    """Evaluate model on test set."""
    logger.info("Evaluating model...")

    X = df[FEATURE_COLS].values
    y_true = df[TARGET_COL].values
    y_pred = model.predict(X)

    # Compute NDCG@k for each user
    ndcg_scores = []
    for user_id in df[GROUP_COL].unique():
        user_mask = df[GROUP_COL] == user_id
        user_y_true = y_true[user_mask].reshape(1, -1)
        user_y_pred = y_pred[user_mask].reshape(1, -1)

        if len(user_y_true[0]) > 1:  # Need at least 2 items to compute NDCG
            ndcg_scores.append(ndcg_score(user_y_true, user_y_pred, k=10))

    ndcg_10 = np.mean(ndcg_scores)

    # AUC (binary classification proxy)
    y_true_binary = (y_true > 0.5).astype(int)
    try:
        auc = roc_auc_score(y_true_binary, y_pred)
    except ValueError:
        auc = 0.0

    # Calibration error (simple binning)
    bins = np.linspace(0, 1, 11)
    bin_indices = np.digitize(y_pred, bins)
    calibration_errors = []
    for i in range(1, len(bins)):
        bin_mask = bin_indices == i
        if bin_mask.sum() > 0:
            mean_pred = y_pred[bin_mask].mean()
            mean_true = y_true[bin_mask].mean()
            calibration_errors.append(abs(mean_pred - mean_true))
    calibration_error = np.mean(calibration_errors) if calibration_errors else 0.0

    metrics = {
        "ndcg_10": ndcg_10,
        "auc": auc,
        "calibration_error": calibration_error,
    }

    logger.info(f"Evaluation metrics: {json.dumps(metrics, indent=2)}")
    return metrics


def save_model(model: lgb.Booster, output_dir: str, model_name: str = "baseline"):
    """Save model and feature importances."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # Save LightGBM model
    model_file = output_path / f"{model_name}_v1.txt"
    model.save_model(str(model_file))
    logger.info(f"Model saved to {model_file}")

    # Save feature importances
    importance_df = pd.DataFrame(
        {
            "feature": FEATURE_COLS,
            "importance": model.feature_importance(importance_type="gain"),
        }
    ).sort_values("importance", ascending=False)

    importance_file = output_path / f"{model_name}_feature_importance.csv"
    importance_df.to_csv(importance_file, index=False)
    logger.info(f"Feature importances saved to {importance_file}")

    return str(model_file), str(importance_file)


def log_to_mlflow(
    model: lgb.Booster,
    metrics: Dict[str, float],
    dataset_hash: str,
    hyperparams: Dict,
    model_file: str,
    importance_file: str,
):
    """Log model and metrics to MLflow."""
    logger.info("Logging to MLflow...")

    mlflow.set_experiment("gramadvisor-recommender")

    with mlflow.start_run(run_name=f"lightgbm_baseline_{datetime.now():%Y%m%d_%H%M}"):
        # Log hyperparameters
        mlflow.log_params(hyperparams)

        # Log metrics
        mlflow.log_metrics(metrics)

        # Log dataset hash
        mlflow.log_param("dataset_hash", dataset_hash)
        mlflow.log_param("random_seed", RANDOM_SEED)
        mlflow.log_param("num_features", len(FEATURE_COLS))

        # Log model
        mlflow.lightgbm.log_model(model, "model")

        # Log artifacts
        mlflow.log_artifact(model_file, "model_files")
        mlflow.log_artifact(importance_file, "model_files")

        logger.info(f"MLflow run: {mlflow.active_run().info.run_id}")


def main():
    parser = argparse.ArgumentParser(
        description="Train GramAdvisor baseline LightGBM ranker"
    )
    parser.add_argument(
        "--data",
        type=str,
        default="data/synthetic/100k_users.parquet",
        help="Path to training data (parquet)",
    )
    parser.add_argument(
        "--output", type=str, default="ml/models", help="Output directory for model"
    )
    parser.add_argument(
        "--mlflow-uri", type=str, default=None, help="MLflow tracking URI (optional)"
    )
    args = parser.parse_args()

    # Set MLflow tracking URI
    if args.mlflow_uri:
        mlflow.set_tracking_uri(args.mlflow_uri)
    elif os.getenv("MLFLOW_TRACKING_URI"):
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI"))

    # Load and prepare data
    df = load_and_prepare_data(args.data)
    dataset_hash = compute_dataset_hash(df)
    logger.info(f"Dataset hash: {dataset_hash}")

    # Train/test split
    train_df, test_df = create_train_test_split(df)

    # Create LightGBM datasets
    train_dataset = create_lgb_dataset(train_df)
    valid_dataset = create_lgb_dataset(test_df)

    # Train model
    model = train_model(train_dataset, valid_dataset)

    # Evaluate
    metrics = evaluate_model(model, test_df)

    # Save model
    model_file, importance_file = save_model(model, args.output)

    # Log to MLflow
    log_to_mlflow(
        model, metrics, dataset_hash, HYPERPARAMS, model_file, importance_file
    )

    logger.info("Training pipeline completed successfully!")

    # Print summary
    print("\n" + "=" * 80)
    print("TRAINING SUMMARY")
    print("=" * 80)
    print(f"Model: LightGBM Ranker")
    print(f"Features: {len(FEATURE_COLS)}")
    print(f"Train samples: {len(train_df)}")
    print(f"Test samples: {len(test_df)}")
    print(f"NDCG@10: {metrics['ndcg_10']:.4f}")
    print(f"AUC: {metrics['auc']:.4f}")
    print(f"Calibration Error: {metrics['calibration_error']:.4f}")
    print(f"Model saved: {model_file}")
    print("=" * 80)


if __name__ == "__main__":
    main()
