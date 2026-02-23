"""
Main training pipeline for hierarchical ML model.

This script orchestrates the complete training process:
1. Load and prepare data
2. Train 5 aspect-specific models
3. Train 1 organizational model
4. Train final decision model (meta-model)
"""

import logging
import sys
from pathlib import Path
from app.ml.training.aspect_model_trainer import AspectModelTrainer
from app.ml.training.data_loader import DataLoader
from app.ml.training.final_decision_model_trainer import FinalDecisionModelTrainer
from app.ml.training.organizational_model_trainer import OrganizationalModelTrainer

# Add project root to path
project_root = (
    Path(__file__).resolve().parents[3]
)  # Go up 3 levels: training -> ml -> app -> root
sys.path.insert(0, str(project_root))


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("training.log")],
)

logger = logging.getLogger(__name__)


def main():
    """Execute the complete hierarchical training pipeline."""

    logger.info("=" * 80)
    logger.info("HIERARCHICAL ML TRAINING PIPELINE")
    logger.info("=" * 80)

    # Configuration
    # TODO: Update to use engineered features after running feature engineering:
    # DATA_PATH = project_root / "app/ml/data/csvs/engineered_features.csv"
    DATA_PATH = project_root / "app/ml/data/csvs/processed_nlp_data.csv"
    MODELS_DIR = project_root / "trained_models"
    RANDOM_STATE = 42
    TEST_SIZE = 0.2

    logger.info(f"Data path: {DATA_PATH}")
    logger.info(f"Models directory: {MODELS_DIR}")
    logger.info(f"Random state: {RANDOM_STATE}")
    logger.info(f"Test size: {TEST_SIZE}")

    # =========================================================================
    # STEP 1: Load and Prepare Data
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 1: DATA LOADING AND PREPARATION")
    logger.info("=" * 80)

    data_loader = DataLoader(
        data_path=str(DATA_PATH), test_size=TEST_SIZE, random_state=RANDOM_STATE
    )

    data_loader.prepare_all()

    # Note: Artifacts (encoders, scalers) are now saved during feature engineering
    # See: poetry run features --help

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

        # Get data split for this aspect
        X_train, X_test, y_train, y_test = data_loader.get_split(f"{aspect}_aspect")

        # Initialize trainer
        trainer = AspectModelTrainer(aspect_name=aspect, random_state=RANDOM_STATE)

        # Train models
        trainer.train(X_train, y_train, X_test, y_test)

        # Save model
        output_dir = MODELS_DIR / "aspect_models" / aspect
        trainer.save_model(output_dir)

        # Store trainer for later use
        aspect_trainers[aspect] = trainer

        logger.info(f"✓ {aspect.capitalize()} model training complete")

    # =========================================================================
    # STEP 3: Train Organizational Model
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 3: TRAINING ORGANIZATIONAL MODEL")
    logger.info("=" * 80)

    # Get organizational data split
    X_train_org, X_test_org, y_train_org, y_test_org = data_loader.get_split(
        "organizational"
    )

    # Initialize trainer
    org_trainer = OrganizationalModelTrainer(random_state=RANDOM_STATE)

    # Train model
    org_trainer.train(X_train_org, y_train_org, X_test_org, y_test_org)

    # Save model
    org_output_dir = MODELS_DIR / "organizational_model"
    org_trainer.save_model(org_output_dir)

    logger.info("✓ Organizational model training complete")

    # =========================================================================
    # STEP 4: Generate Meta-Features (Stage 2 Training Data)
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 4: GENERATING META-FEATURES FOR FINAL MODEL")
    logger.info("=" * 80)

    # Collect probability predictions from all aspect models
    train_aspect_probas = {}
    test_aspect_probas = {}

    for aspect in DataLoader.ASPECTS:
        X_train, X_test, _, _ = data_loader.get_split(f"{aspect}_aspect")

        trainer = aspect_trainers[aspect]

        # Get probability predictions
        train_proba = trainer.predict_proba(X_train)
        test_proba = trainer.predict_proba(X_test)

        train_aspect_probas[aspect] = train_proba
        test_aspect_probas[aspect] = test_proba

        logger.info(
            f"  {aspect}: train_proba={train_proba.shape}, test_proba={test_proba.shape}"
        )

    # Get probability predictions from organizational model
    train_org_proba = org_trainer.predict_proba(X_train_org)
    test_org_proba = org_trainer.predict_proba(X_test_org)

    logger.info(
        f"  organizational: train_proba={train_org_proba.shape}, test_proba={test_org_proba.shape}"
    )

    # =========================================================================
    # STEP 5: Train Final Decision Model (Meta-Model)
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 5: TRAINING FINAL DECISION MODEL (META-MODEL)")
    logger.info("=" * 80)

    # Initialize final model trainer
    final_trainer = FinalDecisionModelTrainer(random_state=RANDOM_STATE)

    # Prepare meta-features
    X_train_meta = final_trainer.prepare_meta_features(
        train_aspect_probas, train_org_proba
    )
    X_test_meta = final_trainer.prepare_meta_features(
        test_aspect_probas, test_org_proba
    )

    # Use the same labels (they're aligned from the original split)
    _, _, y_train_final, y_test_final = data_loader.get_split(
        f"{DataLoader.ASPECTS[0]}_aspect"
    )

    # Train meta-model
    final_trainer.train(X_train_meta, y_train_final, X_test_meta, y_test_final)

    # Save model
    final_output_dir = MODELS_DIR / "final_decision_model"
    final_trainer.save_model(final_output_dir)

    logger.info("✓ Final decision model training complete")

    # =========================================================================
    # TRAINING COMPLETE
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("🎉 TRAINING PIPELINE COMPLETE")
    logger.info("=" * 80)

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

    logger.info("\n  ✓ Final Decision Model:")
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
        sys.exit(1)
