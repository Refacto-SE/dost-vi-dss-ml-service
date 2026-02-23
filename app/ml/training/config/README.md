# Training Configuration Module

## 📋 Overview

This directory contains all configuration classes for the hierarchical ML training pipeline. Each configuration is in its own module for better organization and maintainability.

---

## 📁 Structure

```
config/
├── __init__.py                      # Exports all config classes
├── model_config.py                  # Base training configuration
├── grid_search_config.py            # Hyperparameter search spaces
├── aspect_config.py                 # Aspect-specific settings
├── organizational_config.py         # Organizational model settings
├── final_decision_config.py         # Meta-model configuration
└── pipeline_config.py               # Master pipeline orchestrator
```

---

## 📦 Configuration Classes

### 1. **ModelConfig** (`model_config.py`)

Base configuration for all training operations.

```python
from app.ml.training.config import ModelConfig

config = ModelConfig(
    random_state=42,
    cv_folds=5,
    scoring="f1_weighted",
    n_jobs=-1  # Use all cores
)
```

**Fields:**

- `random_state` - Random seed for reproducibility
- `test_size` - Train/test split ratio
- `cv_folds` - Cross-validation folds
- `scoring` - Metric to optimize
- `n_jobs` - Parallel processing cores
- `verbose` - Logging verbosity

---

### 2. **GridSearchConfig** (`grid_search_config.py`)

Hyperparameter search spaces for all model types.

```python
from app.ml.training.config import GridSearchConfig

grid_config = GridSearchConfig()

# Get params for specific model
rf_params = grid_config.get_params_for_model("RandomForest")
```

**Supported Models:**

- Logistic Regression
- Random Forest
- Gradient Boosting
- Decision Tree
- AdaBoost
- MLP (for meta-model)

---

### 3. **AspectConfig** (`aspect_config.py`)

Configuration for aspect-specific models (marketing, technological, etc.).

```python
from app.ml.training.config import AspectConfig

config = AspectConfig(
    aspect_name="marketing",
    use_grid_search=True
)
```

**Fields:**

- `aspect_name` - Name of aspect (validated)
- `embedding_dimension` - BERT embedding size
- `use_grid_search` - Enable hyperparameter tuning
- `enable_feature_scaling` - Feature normalization

**Validation:** Automatically validates aspect name against valid options.

---

### 4. **OrganizationalConfig** (`organizational_config.py`)

Configuration for organizational model.

```python
from app.ml.training.config import OrganizationalConfig

config = OrganizationalConfig(
    use_grid_search=True,
    missing_value_strategy="median"
)
```

**Fields:**

- `feature_names` - List of organizational features
- `use_grid_search` - Enable hyperparameter tuning
- `enable_feature_scaling` - Enable feature scaling
- `handle_missing_values` - Handle missing data
- `missing_value_strategy` - Imputation strategy

---

### 5. **FinalDecisionConfig** (`final_decision_config.py`)

Configuration for meta-model.

```python
from app.ml.training.config import FinalDecisionConfig

config = FinalDecisionConfig(
    use_grid_search=True
)
```

**Fields:**

- `num_base_models` - Expected number of base models (6)
- `expected_aspects` - List of aspect names
- `use_grid_search` - Enable hyperparameter tuning
- `meta_model_types` - Model types to try

**Methods:**

- `validate_meta_features()` - Validate meta-feature dimensions

---

### 6. **TrainingPipelineConfig** (`pipeline_config.py`)

Master configuration orchestrating all components.

```python
from app.ml.training.config import TrainingPipelineConfig

pipeline_config = TrainingPipelineConfig(
    enable_grid_search=True,
    use_parallel_training=True
)

# Get component configs
marketing_config = pipeline_config.get_aspect_config("marketing")
org_config = pipeline_config.get_organizational_config()
final_config = pipeline_config.get_final_decision_config()
```

**Fields:**

- `data_path` - Path to training data
- `models_output_dir` - Output directory for models
- `model_config` - Base model configuration
- `grid_search_config` - Grid search configuration
- `enable_grid_search` - Global grid search toggle
- `log_level` - Logging level
- `save_training_logs` - Save logs to file
- `log_file` - Log file path
- `use_parallel_training` - Parallel aspect training
- `max_workers` - Number of parallel workers

**Factory Methods:**

- `get_aspect_config(aspect_name)` - Create aspect config
- `get_organizational_config()` - Create organizational config
- `get_final_decision_config()` - Create final decision config

---

## 🎯 Usage Examples

### Basic Usage

```python
# Import from config package
from app.ml.training.config import (
    ModelConfig,
    GridSearchConfig,
    AspectConfig,
    OrganizationalConfig,
    FinalDecisionConfig,
    TrainingPipelineConfig
)

# Use individual configs
model_config = ModelConfig(cv_folds=10)
grid_config = GridSearchConfig()
aspect_config = AspectConfig(aspect_name="marketing")
```

### Pipeline Configuration

```python
from app.ml.training.config import TrainingPipelineConfig

# Master config
pipeline_config = TrainingPipelineConfig(
    enable_grid_search=True,
    model_config=ModelConfig(cv_folds=10)
)

# Auto-create component configs
for aspect in ["marketing", "technological", "financial"]:
    config = pipeline_config.get_aspect_config(aspect)
    # config inherits enable_grid_search from pipeline
```

### Custom Grid Search

```python
from app.ml.training.config import GridSearchConfig

custom_grid = GridSearchConfig(
    random_forest_params={
        "n_estimators": [100, 200, 300],
        "max_depth": [15, 20, 25]
    }
)
```

---

## 🏗️ Design Principles

### 1. **Single Responsibility**

Each config file has one clear purpose:

- `model_config.py` - Training parameters
- `grid_search_config.py` - Hyperparameter spaces
- `aspect_config.py` - Aspect-specific settings
- etc.

### 2. **Dataclasses**

All configs use `@dataclass` for:

- Type safety
- Immutability (optional)
- Auto-generated `__init__`, `__repr__`
- Default values

### 3. **Validation**

Configs validate inputs:

```python
class AspectConfig:
    def __post_init__(self):
        # Validates aspect name
        if self.aspect_name not in valid_aspects:
            raise ValueError(...)
```

### 4. **Factory Pattern**

`TrainingPipelineConfig` creates component configs:

```python
def get_aspect_config(self, aspect_name: str) -> AspectConfig:
    return AspectConfig(
        aspect_name=aspect_name,
        use_grid_search=self.enable_grid_search  # Inherit
    )
```

---

## 📊 Benefits of Separation

### Before (Monolithic `config.py`)

- ❌ 230 lines in one file
- ❌ Hard to navigate
- ❌ All configs mixed together
- ❌ Difficult to find specific config

### After (Modular Structure)

- ✅ Each config in own file (~20-90 lines)
- ✅ Easy to navigate and find
- ✅ Clear separation of concerns
- ✅ Easier to maintain and extend
- ✅ Better IDE support (imports, autocomplete)
- ✅ Easier to test individual configs

---

## 🔄 Backward Compatibility

The same imports still work:

```python
# Still works!
from app.ml.training.config import (
    ModelConfig,
    GridSearchConfig,
    AspectConfig,
    OrganizationalConfig,
    FinalDecisionConfig,
    TrainingPipelineConfig
)
```

All existing code remains compatible! ✅

---

## 📝 Adding New Configurations

To add a new configuration:

1. **Create new file** in `config/` directory:

```python
# config/new_config.py
from dataclasses import dataclass

@dataclass
class NewConfig:
    """Configuration for new feature."""
    setting1: str = "default"
    setting2: int = 42

__all__ = ["NewConfig"]
```

2. **Export in `__init__.py`**:

```python
from app.ml.training.config.new_config import NewConfig

__all__ = [
    # ... existing exports
    "NewConfig",
]
```

3. **Use it**:

```python
from app.ml.training.config import NewConfig

config = NewConfig(setting1="custom")
```

---

## 🎉 Summary

**6 focused configuration files:**

- ✅ `model_config.py` - Base training settings
- ✅ `grid_search_config.py` - Hyperparameter spaces
- ✅ `aspect_config.py` - Aspect-specific config
- ✅ `organizational_config.py` - Organizational config
- ✅ `final_decision_config.py` - Meta-model config
- ✅ `pipeline_config.py` - Pipeline orchestrator

**Benefits:**

- ✅ Better organization
- ✅ Easier navigation
- ✅ Clearer separation of concerns
- ✅ More maintainable
- ✅ Fully backward compatible
