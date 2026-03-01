"""
Main training pipeline for hierarchical ML model.

This script orchestrates the complete training process:
1. Load and prepare data (target variable driven by config)
2. Train 5 aspect-specific models
3. Train 1 organizational model
4. Train final decision model / meta-model

Target variable is configured via TargetConfig:
- TargetVariable.STATUS: predict project status (default)
- TargetVariable.REPAYMENT: predict repayment performance class
"""

import logging

import pickle
from pathlib import Path

from app.ml.training.aspect_model_trainer import AspectModelTrainer
from app.ml.training.config import TrainingPipelineConfig
from app.ml.training.data_loader import DataLoader
from app.ml.training.final_decision_model_trainer import FinalDecisionModelTrainer
from app.ml.training.organizational_model_trainer import OrganizationalModelTrainer

# Add project root to path
project_root = Path(__file__).resolve().parents[3]


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("training.log")],
)

logger = logging.getLogger(__name__)


def main(pipeline_config: TrainingPipelineConfig | None = None) -> None:
    """Execute the complete hierarchical training pipeline.

    Args:
        pipeline_config: Pipeline configuration. Uses defaults if None.
    """
    config = pipeline_config or TrainingPipelineConfig()

    logger.info("=" * 80)
    logger.info("HIERARCHICAL ML TRAINING PIPELINE")
    logger.info("=" * 80)

    DATA_PATH = project_root / config.data_path
    MODELS_DIR = project_root / config.models_output_dir
    MODEL_CFG = config.model_config
    TEST_SIZE = MODEL_CFG.test_size

    logger.info(f"Data path: {DATA_PATH}")
    logger.info(f"Models directory: {MODELS_DIR}")
    logger.info(f"Target variable: {config.target_config.target.value}")
    logger.info(f"Random state: {MODEL_CFG.random_state}")
    logger.info(f"Test size: {TEST_SIZE}")

    # =========================================================================
    # STEP 1: Load and Prepare Data
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 1: DATA LOADING AND PREPARATION")
    logger.info("=" * 80)

    data_loader = DataLoader(
        data_path=str(DATA_PATH),
        target_config=config.target_config,
        test_size=TEST_SIZE,
        random_state=MODEL_CFG.random_state,
    )

    data_loader.prepare_all()

    # Persist the organizational scaler so inference (organizational_feature_extractor)
    # always uses the same transformers that were used during training.
    if data_loader.org_scaler is not None:
        scaler_path = MODELS_DIR / "organizational_scaler.pkl"
        scaler_path.parent.mkdir(parents=True, exist_ok=True)
        with open(scaler_path, "wb") as f:
            pickle.dump(data_loader.org_scaler, f)
        logger.info(f"✓ Organizational scaler saved to {scaler_path}")

    # =========================================================================
    # STEP 2: Train Aspect-Specific Models
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 2: TRAINING ASPECT-SPECIFIC MODELS")
    logger.info("=" * 80)

    aspect_trainers = {}

    for aspect in DataLoader.ASPECTS:
        logger.info(f"\n{'─' * 80}")
        logger.info(f"Training {aspect.upper()} aspect model")
        logger.info(f"{'─' * 80}")

        X_train, X_test, y_train, y_test = data_loader.get_split(f"{aspect}_aspect")

        trainer = AspectModelTrainer(aspect_name=aspect, model_config=MODEL_CFG)
        trainer.train(X_train, y_train, X_test, y_test)

        output_dir = MODELS_DIR / "aspect_models" / aspect
        trainer.save_model(output_dir)

        aspect_trainers[aspect] = trainer
        logger.info(f"✓ {aspect.capitalize()} model training complete")

    # =========================================================================
    # STEP 3: Train Organizational Model
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 3: TRAINING ORGANIZATIONAL MODEL")
    logger.info("=" * 80)

    X_train_org, X_test_org, y_train_org, y_test_org = data_loader.get_split(
        "organizational"
    )

    org_trainer = OrganizationalModelTrainer(model_config=MODEL_CFG)
    org_trainer.train(X_train_org, y_train_org, X_test_org, y_test_org)

    org_output_dir = MODELS_DIR / "organizational_model"
    org_trainer.save_model(org_output_dir)
    logger.info("✓ Organizational model training complete")

    # =========================================================================
    # STEP 4: Generate Meta-Features (Stage 2 Training Data)
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 4: GENERATING META-FEATURES FOR FINAL MODEL")
    logger.info("=" * 80)

    train_aspect_probas = {}
    test_aspect_probas = {}

    for aspect in DataLoader.ASPECTS:
        X_train, X_test, _, _ = data_loader.get_split(f"{aspect}_aspect")

        trainer = aspect_trainers[aspect]
        train_proba = trainer.predict_proba(X_train)
        test_proba = trainer.predict_proba(X_test)

        train_aspect_probas[aspect] = train_proba
        test_aspect_probas[aspect] = test_proba

        logger.info(
            f"  {aspect}: train_proba={train_proba.shape}, "
            f"test_proba={test_proba.shape}"
        )

    train_org_proba = org_trainer.predict_proba(X_train_org)
    test_org_proba = org_trainer.predict_proba(X_test_org)

    logger.info(
        f"  organizational: train_proba={train_org_proba.shape}, "
        f"test_proba={test_org_proba.shape}"
    )

    # =========================================================================
    # STEP 5: Train Final Decision Model (Meta-Model)
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 5: TRAINING FINAL DECISION MODEL (META-MODEL)")
    logger.info("=" * 80)

    final_trainer = FinalDecisionModelTrainer(model_config=MODEL_CFG)

    X_train_meta = final_trainer.prepare_meta_features(
        train_aspect_probas, train_org_proba
    )
    X_test_meta = final_trainer.prepare_meta_features(
        test_aspect_probas, test_org_proba
    )

    _, _, y_train_final, y_test_final = data_loader.get_split(
        f"{DataLoader.ASPECTS[0]}_aspect"
    )

    final_trainer.train(X_train_meta, y_train_final, X_test_meta, y_test_final)

    final_output_dir = MODELS_DIR / "final_decision_model"
    final_trainer.save_model(final_output_dir)
    logger.info("✓ Final decision model training complete")

    # =========================================================================
    # TRAINING COMPLETE
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("🎉 TRAINING PIPELINE COMPLETE")
    logger.info("=" * 80)

    target_name = config.target_config.target.value
    logger.info(f"\nTarget variable: {target_name}")
    logger.info("\nModel Summary:")
    logger.info(f"  📁 Models directory: {MODELS_DIR}")
    logger.info(f"\n  ✓ Aspect Models ({len(aspect_trainers)}):")
    for aspect, trainer in aspect_trainers.items():
        logger.info(
            f"    - {aspect}: {trainer.best_model_name} (F1: {trainer.best_score:.4f})"
        )

    logger.info("\n  ✓ Organizational Model:")
    logger.info(
        f"    - {org_trainer.best_model_name} (F1: {org_trainer.best_score:.4f})"
    )

    logger.info(f"\n  ✓ Final Decision Model (target: {target_name}):")
    logger.info(
        f"    - {final_trainer.best_model_name} (F1: {final_trainer.best_score:.4f})"
    )

    logger.info("\n" + "=" * 80)
    logger.info("All models saved successfully!")
    logger.info("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Training pipeline failed: {e}", exc_info=True)
