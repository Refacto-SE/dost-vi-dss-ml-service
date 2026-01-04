# DOST VI Decision Support System – Machine Learning Service

<div align="center">

<p align="center">
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/python/python-original.svg" alt="Python" width="56" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/fastapi/fastapi-original.svg" alt="FastAPI" width="56" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://upload.wikimedia.org/wikipedia/commons/0/05/Scikit_learn_logo_small.svg" alt="scikit-learn" width="56" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/numpy/numpy-original.svg" alt="NumPy" width="56" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/pandas/pandas-original.svg" alt="pandas" width="56" />
</p>

![Python](https://img.shields.io/badge/Python-3.12+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST%20API-green)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-orange)
![NumPy](https://img.shields.io/badge/NumPy-Numerical%20Computing-blueviolet)
![pandas](https://img.shields.io/badge/pandas-Data%20Processing-lightgrey)

</div>


---

## 📌 Overview

This repository contains the **Machine Learning and AI service** for the  
**DOST VI Decision Support System (DSS)**.

The service is responsible for:

- Training machine learning models
- Running predictions
- Generating AI-based recommendations
- Serving ML inference via a REST API

This service operates as an **internal backend component** and is intended to be accessed **only by the NestJS backend**.

---

## 🧠 Responsibilities

This service **does**:

- Handle ML model training and retraining
- Perform inference for prediction and recommendation
- Serialize and load trained models using `.pkl` files
- Expose FastAPI endpoints for backend consumption

This service **does NOT**:

- Store training datasets in the repository
- Handle authentication for end users
- Act as a public API

---

## 🔐 Security Model

- REST-based internal communication
- Requests must originate from the **NestJS backend**
- Authentication is enforced via a shared internal key

Required environment variable:

```env
ML_SERVICE_AUTH_KEY=yourkey
```

---

## ⚙️ Tech Stack

- **Language:** Python
- **Framework:** FastAPI
- **Machine Learning:**

  - scikit-learn
  - XGBoost
  - pandas
  - numpy

- **Model Storage:** `.pkl`
- **Dependency Management:** Poetry
- **Testing:** pytest
- **Linting & Formatting:** ruff
- **Pre-commit Hooks:** pre-commit
- **Containerization:** Docker
- **CI:** GitHub Actions

---

## 📂 Project Structure

```text
.
├── .github/                 # CI workflows (QA and Docker checks)
├── app/
│   ├── core/                # Core configuration and shared logic
│   ├── models/              # ML models and model-loading logic
│   ├── routers/             # FastAPI route definitions
│   ├── schemas/             # Request/response schemas
│   ├── tests/               # Unit and integration tests
│   ├── utils/               # Utility functions
│   ├── main.py              # FastAPI application entry point
│   └── __init__.py
├── Dockerfile               # Docker build configuration
├── pyproject.toml           # Poetry project configuration
├── poetry.lock              # Locked dependency versions
├── requirements.txt         # Dependency list (compatibility)
├── .pre-commit-config.yaml  # Pre-commit hooks
├── .env                     # Environment variables (not committed)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### 1️⃣ Install Dependencies

Ensure **Poetry** is installed:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Install project dependencies:

```bash
poetry install --no-root
```

> Development dependencies (pytest, ruff, pre-commit) are included by default.

---

### 2️⃣ Set Up Pre-commit Hooks

```bash
poetry run pre-commit install
```

This enables automatic linting and formatting before each commit.

---

### 3️⃣ Run the Service Locally

Create a `.env` file:

```env
ML_SERVICE_AUTH_KEY=yourkey
```

Start the service:

```bash
poetry run uvicorn app.main:app --reload
```

Verify the service is running:

- Open: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- Expected response:

```json
{ "message": "Service is alive!" }
```

---

## 🐳 Running with Docker

This service is fully containerized and designed to run as a **separate container**.

### 1️⃣ Build the Docker Image

```bash
docker build -t dost-vi-dss-ml-service .
```

---

### 2️⃣ Run the Container

```bash
docker run --env-file .env -p 8000:8000 dost-vi-dss-ml-service
```

- Container port `8000` → host port `8000`
- Access via:

  - [http://localhost:8000](http://localhost:8000)
  - [http://127.0.0.1:8000](http://127.0.0.1:8000)

---

## 🧪 Development

### Run Tests

```bash
poetry run pytest
```

---

### Code Formatting & Linting

```bash
poetry run ruff check .          # Lint checks
poetry run ruff check . --fix    # Auto-fix issues
poetry run ruff format .         # Format code
```

---

## 📦 Poetry Commands Reference

| Command                            | Description                                  |
| ---------------------------------- | -------------------------------------------- |
| `poetry install`                   | Install dependencies                         |
| `poetry add <package>`             | Add a dependency                             |
| `poetry add --group dev <package>` | Add a development dependency                 |
| `poetry remove <package>`          | Remove a dependency                          |
| `poetry update`                    | Update all dependencies                      |
| `poetry run <command>`             | Run a command inside the virtual environment |
| `poetry shell`                     | Activate virtual environment shell           |
| `poetry lock`                      | Update `poetry.lock`                         |

---

## 🔄 CI/CD

### Quality Assurance Pipeline

Triggered on:

- Push to **any branch**

Includes:

- Linting
- Formatting checks
- Tests
- Build validation

### Docker Pipeline

Triggered on:

- Pull Requests to `staged` and `main`

Includes:

- Docker build
- Container startup verification

---

## 📎 Notes

- Training datasets are **not committed** to this repository
- Data is managed externally and coordinated with the backend
- This repository focuses strictly on ML logic and inference APIs
