# Contributing Guidelines

Thank you for contributing to the **DOST VI Decision Support System - Machine Learning Service**.

These guidelines ensure the codebase remains clean, predictable, and maintainable. Please read carefully before contributing.

---

## 🌿 Branching Strategy

We follow a **two-stage merge workflow**:

```
feature branches → staged → main
```

### Branch Usage

| Branch      | Purpose                            |
| ----------- | ---------------------------------- |
| `type/name` | Individual feature or fix branches |
| `staged`    | Integration and testing branch     |
| `main`      | Production-ready, stable code      |

### Branch Naming Convention

Use the following format:

```
type/short-description
```

**Examples:**

```
feat/repayment-risk-classifier
fix/prediction-input-validation
refactor/feature-engineering
docs/api-endpoint-documentation
```

### Pull Request Rules

- All PRs **must target `staged`** branch
- Never push directly to `staged` or `main`
- Only tested and verified code from `staged` is merged into `main`
- CI must pass before any merge

---

## 🧾 Commit Message Standards

This repository follows **Conventional Commits** format.

### Format

```
type: description
```

### Common Types

| Type       | Usage                                      |
| ---------- | ------------------------------------------ |
| `feat`     | New feature or functionality               |
| `fix`      | Bug fix                                    |
| `refactor` | Code restructuring without behavior change |
| `docs`     | Documentation changes                      |
| `style`    | Code style/formatting (no logic change)    |
| `test`     | Adding or updating tests                   |
| `chore`    | Maintenance tasks, dependencies            |
| `perf`     | Performance improvements                   |

**Good Examples:**

```
feat: add repayment risk classifier model
fix: validate input schema for prediction endpoint
refactor: simplify feature engineering pipeline
test: add edge case coverage for missing values
```

**Bad Examples:**

```
update stuff
fix things
WIP
changes
```

---

## 📁 Project Structure Rules

- Follow the documented folder structure in `README.md`
- Keep training logic separate from inference logic
- Store models in `trained_models/` (never commit them)
- Use `app/services/` for business logic
- Keep routers thin, delegate to services

### Code Organization

- `app/core/` → Configuration and shared logic
- `app/models/` → ML model loading and management
- `app/routers/` → FastAPI route definitions
- `app/schemas/` → Pydantic request/response schemas
- `app/services/` → Business logic and ML operations
- `app/tests/` → Unit and integration tests
- `app/utils/` → Helper functions

---

## 🧩 Development Guidelines

### Python Standards

- Follow **PEP 8** style guide
- Use type hints for all function signatures
- Keep functions small and focused
- Prefer explicit logic over implicit behavior
- Write self-documenting code

### Code Quality

- Use **ruff** for linting and formatting
- Implement proper error handling
- Validate all inputs using Pydantic
- Log appropriately (not excessively)
- Handle edge cases explicitly

### Machine Learning Standards

- Feature engineering must be deterministic
- Models must be reproducible
- Document model assumptions and limitations
- Version models appropriately
- Test predictions with known inputs

---

## 🧠 Machine Learning Guidelines

### Model Development

- Training logic lives in this repository
- **Training datasets must never be committed**
- Models are serialized using `.pkl` format
- Use consistent feature engineering across train/inference
- Document feature definitions clearly

### Model Management

- Version models semantically (e.g., `v1.0.0`)
- Store models in `trained_models/` directory
- Load models on service startup
- Implement model fallback mechanisms
- Log model performance metrics

### Reproducibility

- Set random seeds for reproducibility
- Document data preprocessing steps
- Version control feature engineering code
- Track model hyperparameters
- Maintain experiment logs

---

## 🧪 Testing Requirements

Tests are **required** for:

- Prediction and recommendation endpoints
- Feature engineering logic
- Input validation and error handling
- Model loading and caching
- Edge cases and failure scenarios

### Running Tests

```bash
poetry run pytest              # Run all tests
poetry run pytest -v           # Verbose output
poetry run pytest --cov=app    # With coverage
```

### Test Guidelines

- Test both happy paths and edge cases
- Use fixtures for common test data
- Mock external dependencies
- Test error handling explicitly
- Maintain high test coverage

---

## 🔐 Security Rules

- **Never commit `.env` files**
- Never commit training datasets
- This service is internal-only (backend access only)
- Authentication via `ML_SERVICE_AUTH_KEY`
- Validate all API inputs
- Do not add public-facing authentication
- Handle sensitive data appropriately

---

## 🚀 Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feat/your-feature-name
```

### 2. Make Your Changes

- Write clean, readable code
- Follow existing patterns and conventions
- Add tests for critical logic
- Update documentation if needed

### 3. Run Quality Checks

```bash
poetry run ruff check .        # Linting
poetry run ruff format .       # Formatting
poetry run pytest              # Tests
poetry run mypy app            # Type checking (if configured)
```

### 4. Commit Your Changes

```bash
git add .
git commit -m "feat: add new feature description"
```

### 5. Push and Create PR

```bash
git push origin feat/your-feature-name
```

- Open a Pull Request targeting `staged`
- Use the provided PR template
- Ensure CI passes
- Request review from maintainers

### 6. Address Review Feedback

- Make requested changes
- Keep PRs focused and avoid scope creep
- Squash commits if needed before merging

---

## 🔄 CI/CD Pipeline

### QA Pipeline (runs on every push)

- Linting with ruff
- Code formatting validation
- Unit and integration tests
- Type checking

### Docker Pipeline (runs on PRs to `staged` and `main`)

- Docker image build verification
- Container startup checks
- Runtime sanity checks

> ⚠️ **All CI checks must pass before merge**

---

## 📦 Dependency Management

### Using Poetry

```bash
poetry add <package>              # Add production dependency
poetry add --group dev <package>  # Add development dependency
poetry remove <package>           # Remove dependency
poetry update                     # Update all dependencies
poetry lock                       # Update lock file
```

### Guidelines

- Justify all new dependencies
- Pin versions for production dependencies
- Keep dependencies minimal
- Review security advisories regularly

---

## 🚫 What Not To Do

- ❌ Do not commit environment files (`.env`)
- ❌ Do not commit training datasets or large files
- ❌ Do not commit trained model files (`.pkl`)
- ❌ Do not push directly to `staged` or `main`
- ❌ Do not merge PRs with failing CI
- ❌ Do not skip tests for ML logic
- ❌ Do not use global state or mutations
- ❌ Do not add public-facing authentication

---

## 💡 Best Practices

- Write clear, self-documenting code
- Add docstrings for complex functions
- Use type hints consistently
- Keep functions pure when possible
- Handle errors gracefully
- Log important operations
- Document model assumptions
- Ask questions when unclear

---

## 📞 Getting Help

If you need clarification on:

- Model design decisions
- Feature engineering approaches
- API contracts with the backend
- Performance optimization

Please open a discussion or ask maintainers before implementing.

---

## 📝 Final Notes

- Code quality and correctness are prioritized over speed
- This is a production-target system
- All contributions are reviewed thoroughly
- Be respectful and professional in all interactions

Thank you for contributing to the DOST VI Decision Support System!
