# Feature Engineering Module

## Overview

The `ml/features` module provides a modular, extensible feature engineering pipeline for the DOST VI DSS ML Service. It follows a builder pattern where individual feature builders are auto-discovered and orchestrated by a central pipeline.

## Architecture

```
ml/features/
│
├── __init__.py          # Module exports
├── main.py              # CLI entrypoint
├── pipeline.py          # Orchestrates builders, writes output CSV
├── base.py              # Abstract base class for feature builders
├── registry.py          # Auto-discovers and registers builders
│
├── builders/
│   ├── __init__.py
│   ├── organizational.py    # Numeric/organizational feature builder
│   └── ...                  # Drop new builders here, auto-registered
│
└── transforms/
    ├── __init__.py
    ├── scalers.py       # Scaler utilities (Standard, MinMax, Robust)
    └── encoders.py      # Encoder utilities (Label, OneHot, Safe)
```

## Key Concepts

### 1. Feature Builders

Feature builders are classes that inherit from `BaseFeatureBuilder` and implement:

- `fit(df)` - Learn transformations from training data
- `transform(df)` - Apply transformations to data
- `get_feature_names()` - Return list of feature names
- `name` property - Unique identifier for the builder

**Example:**

```python
from app.ml.features.base import BaseFeatureBuilder

class MyFeatureBuilder(BaseFeatureBuilder):
    @property
    def name(self) -> str:
        return "my_features"

    def fit(self, df: pd.DataFrame) -> "MyFeatureBuilder":
        # Learn transformations
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        # Apply transformations
        return transformed_df

    def get_feature_names(self) -> List[str]:
        return ["feature1", "feature2"]
```

### 2. Auto-Discovery

Builders placed in `builders/` are automatically discovered and registered. No manual registration needed!

Just create a file in `builders/`, define your class inheriting from `BaseFeatureBuilder`, and it's ready to use.

### 3. Feature Pipeline

The `FeaturePipeline` class orchestrates multiple builders:

```python
from app.ml.features.pipeline import FeaturePipeline

# Initialize with specific builders or all registered ones
pipeline = FeaturePipeline(builder_names=["organizational"])

# Fit on training data
pipeline.fit(train_df)

# Transform new data
features = pipeline.transform(test_df)

# Or fit and transform together
features = pipeline.fit_transform(train_df)
```

## Usage

### Via CLI

```bash
# Show available builders
poetry run python app/ml/features/main.py --show-builders

# Run full pipeline (all builders)
poetry run python app/ml/features/main.py \
    --input app/ml/data/csvs/processed_nlp_data.csv \
    --output app/ml/data/csvs/engineered_features.csv \
    --include-target

# Run specific builders only
poetry run python app/ml/features/main.py \
    --input app/ml/data/csvs/processed_nlp_data.csv \
    --output app/ml/data/csvs/engineered_features.csv \
    --builders organizational \
    --include-target
```

### Programmatic Usage

```python
import pandas as pd
from app.ml.features.pipeline import FeaturePipeline

# Load data
df = pd.read_csv("data.csv")

# Create pipeline
pipeline = FeaturePipeline()

# Fit and transform
features = pipeline.fit_transform(df)

# Save to CSV
pipeline.save_features(df, "output.csv", include_target=True)
```

## Organizational Feature Builder

The `OrganizationalFeatureBuilder` handles:

- **Categorical encoding**: profit_status, organization_type, enterprise_type
- **Numeric features**: years_operated, total_workers, ifund, etc.
- **Missing value imputation**: Median for numeric, mode for categorical
- **Feature scaling**: StandardScaler normalization

**Features:**

- Graceful handling of unseen categories
- Automatic detection of categorical vs numeric columns
- Median/mode imputation for missing values
- Standardized scaling for model readiness

## Adding New Builders

1. Create a new file in `builders/`, e.g., `builders/textual.py`
2. Define a class inheriting from `BaseFeatureBuilder`
3. Implement required methods (`fit`, `transform`, `get_feature_names`, `name`)
4. That's it! The builder is auto-discovered on next import

**Example:**

```python
# builders/textual.py
from app.ml.features.base import BaseFeatureBuilder
import pandas as pd

class TextualFeatureBuilder(BaseFeatureBuilder):
    @property
    def name(self) -> str:
        return "textual"

    def fit(self, df: pd.DataFrame) -> "TextualFeatureBuilder":
        # Learn text transformations (e.g., TF-IDF, word embeddings)
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        # Apply transformations
        return transformed_df

    def get_feature_names(self) -> List[str]:
        return self.feature_names
```

## Integration with Training Pipeline

The feature engineering pipeline should run **before** the training pipeline:

```bash
# Step 1: Engineer features
poetry run python app/ml/features/main.py \
    --input app/ml/data/csvs/processed_nlp_data.csv \
    --output app/ml/data/csvs/engineered_features.csv \
    --include-target

# Step 2: Train models on engineered features
poetry run python app/ml/training/main.py
```

The training `DataLoader` now expects pre-engineered features and no longer performs encoding/scaling internally.

## Benefits

1. **Separation of Concerns**: Feature engineering separated from model training
2. **Modularity**: Easy to add/remove/modify feature builders
3. **Reusability**: Builders can be reused across different pipelines
4. **Testability**: Each builder can be tested independently
5. **Maintainability**: Clear structure makes code easier to maintain
6. **Extensibility**: Auto-discovery makes adding features trivial

## Future Enhancements

- Add BERT embedding feature builder
- Add text feature builder (TF-IDF, n-grams)
- Add interaction feature builder (feature crosses)
- Add polynomial feature builder
- Add feature selection utilities
- Add feature importance analysis
- Integration with hyperparameter tuning
