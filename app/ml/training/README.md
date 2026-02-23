# Hierarchical ML Training Pipeline

This directory contains the complete training pipeline for the hierarchical machine learning system that predicts project status.

## 📋 Overview

The system uses a **two-stage hierarchical architecture**:

### Stage 1: Base Models

- **5 Aspect Models** - Each trained on BERT embeddings from one aspect:
  - Marketing
  - Technological
  - Financial
  - Management
  - Socio-Economic

- **1 Organizational Model** - Trained on numeric organizational features:
  - Profit status
  - Organization type
  - Enterprise type
  - Years operated
  - Total workers
  - iFund amount
  - Total project cost
  - Proponent equity
  - Repayment rate

### Stage 2: Meta-Model

- **Final Decision Model** - Aggregates probability predictions from all 6 base models

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Input Data                                │
│  • 5 Aspect BERT Embeddings (independent)                       │
│  • Organizational Numeric Features                              │
│  • Target: Status (7 classes)                                   │
└─────────────────────────────────────────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Stage 1: Base Models                          │
├──────────────────┬──────────────────┬──────────────────┬────────┤
│ Marketing Model  │ Tech Model       │ Financial Model  │ ...    │
│ Input: Marketing │ Input: Tech      │ Input: Financial │        │
│ BERT Embeddings  │ BERT Embeddings  │ BERT Embeddings  │        │
│ Output: P(Status)│ Output: P(Status)│ Output: P(Status)│        │
└──────────────────┴──────────────────┴──────────────────┴────────┘
                              │
                 ┌────────────┴────────────┐
                 │ Organizational Model    │
                 │ Input: Numeric Features │
                 │ Output: P(Status)       │
                 └─────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│            Stage 2: Final Decision Model (Meta-Model)            │
│                                                                  │
│  Input: Concatenated probabilities from all 6 base models       │
│  • P_marketing[class_0, class_1, ..., class_6]                  │
│  • P_technological[class_0, class_1, ..., class_6]              │
│  • P_financial[class_0, class_1, ..., class_6]                  │
│  • P_management[class_0, class_1, ..., class_6]                 │
│  • P_socio_economic[class_0, class_1, ..., class_6]             │
│  • P_organizational[class_0, class_1, ..., class_6]             │
│                                                                  │
│  Output: Final P(Status)                                         │
└─────────────────────────────────────────────────────────────────┘
                              ▼
                    Final Prediction + Confidence
```

## 📁 Module Structure

```
training/
├── __init__.py                           # Module exports
├── main.py                               # Main training pipeline
├── data_loader.py                        # Data loading and preprocessing
├── aspect_model_trainer.py               # Aspect-specific model training
├── organizational_model_trainer.py       # Organizational model training
└── final_decision_model_trainer.py       # Meta-model training
```

## 🚀 Usage

### Run Complete Training Pipeline

```bash
# From project root
poetry run python app/ml/training/main.py
```

This will:

1. Load and preprocess data
2. Train all 5 aspect models
3. Train the organizational model
4. Generate meta-features (probability predictions)
5. Train the final decision model
6. Save all models and metrics

### Output Structure

After training, the following directory structure will be created:

```
trained_models/
├── label_encoder.pkl                    # Global label encoder
├── organizational_scaler.pkl            # Feature scaler
│
├── aspect_models/
│   ├── marketing/
│   │   ├── model.pkl
│   │   ├── config.json
│   │   ├── metrics.json
│   │   └── feature_schema.json
│   ├── technological/
│   ├── financial/
│   ├── management/
│   └── socio_economic/
│
├── organizational_model/
│   ├── model.pkl
│   ├── config.json
│   ├── metrics.json
│   └── feature_schema.json
│
└── final_decision_model/
    ├── model.pkl
    ├── config.json
    ├── metrics.json
    └── feature_schema.json
```

## 📊 Model Selection

For each model type (aspect, organizational, final), multiple classifiers are trained:

- Logistic Regression
- Random Forest
- Gradient Boosting
- Decision Tree
- AdaBoost
- MLP (final model only)

The best performing model is selected based on **F1-weighted score** and saved.

## 🎯 Key Features

### Data Preparation

- **Stratified train-test split** (80/20) to maintain class distribution
- **Independent embeddings** - Each aspect uses its own BERT embeddings
- **Feature scaling** - Organizational features are standardized
- **Missing value handling** - Median imputation for numeric features
- **Categorical encoding** - Label encoding for categorical features

### Training

- **Reproducibility** - All random seeds are fixed (default: 42)
- **Class balancing** - Models use class weights to handle imbalanced data
- **Early stopping** - MLP uses validation set for early stopping
- **Comprehensive metrics** - Accuracy, F1 (macro/weighted), ROC-AUC, per-class metrics

### Model Artifacts

Each model directory contains:

- `model.pkl` - Serialized trained model
- `config.json` - Model configuration and hyperparameters
- `metrics.json` - Evaluation metrics on test set
- `feature_schema.json` - Input feature specifications

## 🔍 Data Requirements

The training pipeline expects a CSV file with the following columns:

**Target:**

- `Status` - Project status (7 classes: OnGoing, UpToDate, Delayed, Graduated, Completed, Terminated, Withdrawn)

**Aspect Embeddings (BERT):**

- `marketing_bert_embeddings` - String representation of list
- `technological_bert_embeddings`
- `financial_bert_embeddings`
- `management_bert_embeddings`
- `socio_economic_bert_embeddings`

**Organizational Features (Numeric):**

- `profit_status` - Categorical
- `organization_type` - Categorical
- `enterprise_type` - Categorical
- `years_operated` - Numeric
- `total_workers` - Numeric
- `ifund` - Numeric
- `total_project_cost` - Numeric
- `proponent_equity` - Numeric
- `repayment_rate` - Numeric

## 📈 Metrics and Evaluation

All models are evaluated using:

1. **Accuracy** - Overall correct predictions
2. **F1-Score (Macro)** - Unweighted average of per-class F1
3. **F1-Score (Weighted)** - Class-weighted average F1 (used for model selection)
4. **ROC-AUC** - Multi-class AUC using one-vs-rest strategy
5. **Classification Report** - Per-class precision, recall, F1

Results are saved in `metrics.json` for each model.

## 🔄 Inference Pipeline

After training, the inference pipeline works as follows:

1. **Extract features** from input:
   - Generate BERT embeddings for each aspect
   - Extract organizational features

2. **Stage 1 predictions**:
   - Pass each aspect embedding to its respective model → get probabilities
   - Pass organizational features to organizational model → get probabilities

3. **Stage 2 prediction**:
   - Concatenate all 6 probability vectors
   - Pass to final decision model → get final prediction

4. **Output**:
   - Predicted status class
   - Confidence score
   - Per-aspect contribution (from probabilities)

## ⚙️ Configuration

Key parameters can be modified in `main.py`:

```python
DATA_PATH = "path/to/processed_nlp_data.csv"
MODELS_DIR = "path/to/trained_models"
RANDOM_STATE = 42
TEST_SIZE = 0.2
```

For model-specific hyperparameters, edit the respective trainer files:

- `aspect_model_trainer.py`
- `organizational_model_trainer.py`
- `final_decision_model_trainer.py`

## 🚨 Important Notes

1. **No data leakage** - Train-test splits are created once and used consistently across all models
2. **Independent embeddings** - Each aspect model uses only its own embeddings
3. **Meta-learning** - Final model only uses probability predictions, not raw features
4. **Reproducibility** - All random operations use fixed seeds
5. **Class imbalance** - Models use `class_weight="balanced"` to handle imbalanced classes

## 🐛 Troubleshooting

### Missing embeddings

Ensure all aspect embedding columns exist in the CSV:

- `marketing_bert_embeddings`
- `technological_bert_embeddings`
- `financial_bert_embeddings`
- `management_bert_embeddings`
- `socio_economic_bert_embeddings`

### Memory issues

If you encounter memory errors:

- Reduce batch sizes in embedding generation
- Use simpler models (Logistic Regression instead of ensemble methods)
- Reduce `n_estimators` in Random Forest/Gradient Boosting

### Poor performance

- Check class distribution (use `Status_Binary` for binary classification if needed)
- Increase training data if possible
- Try different hyperparameters
- Check for data quality issues (missing values, outliers)

## 📝 Logging

Training progress is logged to:

- **Console** - Real-time progress
- **training.log** - Complete training log

## 🧪 Testing

After training, verify models by:

1. Checking `metrics.json` files for reasonable performance
2. Ensuring all expected files are created
3. Loading models and running test predictions

## 🔗 Related Files

- `/app/ml/data/` - Data preprocessing scripts
- `/app/ml/nlp/` - NLP and BERT embedding generation
- `/trained_models/` - Saved model artifacts

## 📚 References

- Scikit-learn documentation: https://scikit-learn.org/
- BERT embeddings: sentence-transformers library
- Meta-learning: Stacked generalization approach
